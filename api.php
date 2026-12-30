<?php
/*
 * Tidfull (f.d. Sisyfos) – server för krypterad lagring (0.13.0; organisationer 0.16.1)
 * Copyright (C) 2026 Agrell Arkitektur. Fri programvara under GNU GPL v3 eller senare.
 *
 * Servern lagrar bara det som redan är krypterat på användarens enhet: valvet (boknyckeln låst
 * med lösenordet och med återställningsnyckeln) och den krypterade bokfilen (.sisyfos). Den ser
 * aldrig lösenordet, boknyckeln eller innehållet.
 *
 * Inloggning: ur lösenordet tar appen 512 bitar med PBKDF2 (valvets salt). De första 256 låser
 * upp boknyckeln och lämnar aldrig enheten; de sista 256 skickas hit som inloggningshemlighet,
 * och servern sparar bara password_hash() av dem.
 *
 * Lagring: inga databaser – JSON-filer med flock. Står 'data' i api-config.php används den mappen
 * (0.20.4, t.ex. /srv/apps/data/sisyfos på en server med Caddy). Annars läggs datamappen utanför
 * webbroten om PHP får skriva där (../../sisyfos-data räknat från den här filen), och sist i
 * ./data/ som spärras med .htaccess – det läget vägras när servern inte är Apache, eftersom andra
 * servrar inte läser .htaccess. Kontots mapp får ett namn som inte går att gissa (HMAC av e-postadressen).
 *
 * Administratör: om api-config.php finns och innehåller 'admin' (sha256 av en adminnyckel) kan
 * den som har nyckeln skapa inbjudningskoder, se konton och ta bort dem. På webbhotellet skrivs filen
 * av publiceringen på GitHub från hemligheten SISYFOS_ADMIN_KEY; på en egen server läggs den dit för
 * hand en gång:  <?php return ['admin' => '<sha256 av nyckeln>', 'data' => '/srv/apps/data/sisyfos'];
 *
 * Inga cookies, inga CORS-rubriker (bara samma ursprung), ingen loggning av innehåll.
 */

declare(strict_types=1);

const API_VERSION   = 2;                   // 2 = organisationer (0.16.1)
const QUOTA         = 20 * 1024 * 1024;    // per konto: bok + tidigare versioner
const MAX_BOOK      = 10 * 1024 * 1024;    // största enskilda bokfil
const KEEP_HISTORY  = 10;                  // tidigare versioner som sparas
const TOKEN_DAYS    = 90;                  // enhetens inloggning gäller så länge sedan senaste användning
const MAX_TOKENS    = 20;                  // inloggade enheter per konto
const FAIL_WINDOW   = 900;                 // sekunder
const FAIL_ACCOUNT  = 8;                   // misslyckade inloggningar per konto från samma avsändare och fönster
const FAIL_TOTAL    = 60;                  // … per konto från alla avsändare tillsammans (0.21.2)
const FAIL_IP       = 30;                  // misslyckade försök per IP och fönster
const KDF_NAME      = 'PBKDF2-SHA-256';
const KDF_ITER      = 600000;
const ORG_MAX       = 10;                  // medlemmar per organisation, admin inräknad
const ORG_QUOTA     = 50 * 1024 * 1024;    // per organisation: alla delar

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
header('X-Frame-Options: DENY');

/* ---------- svar och indata ---------- */
function svar(int $status, array $data = []): never {
  http_response_code($status);
  echo json_encode(['ok' => $status < 400] + $data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
  exit;
}
function fel(int $status, string $kod, string $text, array $extra = []): never {
  svar($status, ['error' => $kod, 'message' => $text] + $extra);
}
function body(int $max = 65536): string {
  $raw = file_get_contents('php://input', false, null, 0, $max + 1);
  if ($raw === false) fel(400, 'body', 'Begäran kunde inte läsas.');
  if (strlen($raw) > $max) fel(413, 'too_large', 'Begäran är för stor.');
  return $raw;
}
function json_in(): array {
  $in = json_decode(body(), true);
  if (!is_array($in)) fel(400, 'format', 'Felaktigt format.');
  return $in;
}
function email_norm(mixed $e): string {
  $e = mb_strtolower(trim((string)$e), 'UTF-8');
  if ($e === '' || strlen($e) > 200 || !filter_var($e, FILTER_VALIDATE_EMAIL)) fel(400, 'email', 'E-postadressen ser inte rätt ut.');
  return $e;
}
function b64ok(mixed $s, int $bytes): string {
  $s = (string)$s; $d = base64_decode($s, true);
  if ($d === false || strlen($d) !== $bytes) fel(400, 'format', 'Felaktigt format.');
  return $s;
}
function check_vault(mixed $v): array {
  if (!is_array($v) || !isset($v['id'], $v['kdf']['salt'], $v['kdf']['iter'], $v['pw']['iv'], $v['pw']['ct'])) fel(400, 'vault', 'Valvet saknas eller är ofullständigt.');
  if (($v['kdf']['name'] ?? '') !== KDF_NAME || (int)$v['kdf']['iter'] < 100000) fel(400, 'vault', 'Valvet har okända inställningar.');
  b64ok($v['kdf']['salt'], 16);
  if (strlen(json_encode($v)) > 8192) fel(400, 'vault', 'Valvet är för stort.');
  return $v;
}

/* ---------- datamappen ---------- */
function data_dir(): array {
  static $res = null;
  if ($res) return $res;
  $vald = trim((string)(config()['data'] ?? ''));
  if ($vald !== '') {
    // Inställd datamapp (0.20.4): används den eller ingen – ingen reserv i webbroten
    $vald = rtrim($vald, '/');
    if (!is_dir($vald)) @mkdir($vald, 0700, true);
    if (!is_dir($vald) || !is_writable($vald)) fel(500, 'storage', 'Servern kan inte skriva i datamappen som står i api-config.php.');
    foreach (['acc', 'org'] as $sub) if (!is_dir("$vald/$sub")) mkdir("$vald/$sub", 0700);
    return $res = ['outside', $vald];
  }
  $apache = stripos((string)($_SERVER['SERVER_SOFTWARE'] ?? ''), 'apache') !== false || stripos((string)($_SERVER['SERVER_SOFTWARE'] ?? ''), 'litespeed') !== false;
  $ute = dirname(__DIR__, 2) . '/sisyfos-data';
  $inne = __DIR__ . '/data';
  $lagen = [['outside', $ute]];
  if ($apache || getenv('SISYFOS_INSIDE_OK') === '1') $lagen[] = ['inside', $inne];
  foreach ($lagen as [$mode, $dir]) {
    if (!is_dir($dir)) @mkdir($dir, 0700, true);
    if (is_dir($dir) && is_writable($dir)) {
      if ($mode === 'inside') {
        $ht = "# Sisyfos: datamappen ska aldrig visas på webben\nRequire all denied\n<IfModule !mod_authz_core.c>\n  Deny from all\n</IfModule>\nOptions -Indexes\n";
        if (@file_get_contents("$dir/.htaccess") !== $ht) file_put_contents("$dir/.htaccess", $ht, LOCK_EX);
        if (!is_file("$dir/index.html")) file_put_contents("$dir/index.html", '');
      }
      foreach (['acc', 'org'] as $sub) if (!is_dir("$dir/$sub")) mkdir("$dir/$sub", 0700);
      return $res = [$mode, $dir];
    }
  }
  fel(500, 'storage', $apache ? 'Servern kan inte skriva någonstans. Kontrollera rättigheterna för mappen sisyfos/ på webbhotellet.'
    : 'Servern kan inte skriva utanför webbroten. Ange en datamapp med \'data\' i api-config.php – mappen data/ i webbroten skyddas bara av Apache.');
}
function dpath(string $rel): string { return data_dir()[1] . '/' . $rel; }
function secret(): string {
  $f = dpath('secret.key');
  if (!is_file($f)) {
    $fp = fopen($f, 'c+'); flock($fp, LOCK_EX);
    if (filesize($f) === 0) { fwrite($fp, bin2hex(random_bytes(32))); fflush($fp); }
    flock($fp, LOCK_UN); fclose($fp); clearstatcache(true, $f);
  }
  $s = trim((string)file_get_contents($f));
  if (strlen($s) !== 64) fel(500, 'storage', 'Serverns nyckelfil är skadad.');
  return $s;
}
function acc_id(string $email): string { return substr(hash_hmac('sha256', 'acc|' . $email, secret()), 0, 40); }
function acc_dir(string $id): string { return dpath('acc/' . $id); }

/* Skriv en fil så att den är hel eller inte ändrad alls (0.21.2): först till en tillfällig fil, där antalet byte
   kontrolleras (full disk ger en halv fil utan fel), sedan byts namnet. Svarar 507 om det inte gick – eller false med $soft. */
function write_tmp(string $tmp, string $raw): bool {
  clearstatcache(true, $tmp);
  $n = @file_put_contents($tmp, $raw);
  if ($n === strlen($raw)) return true;
  @unlink($tmp); return false;
}
function write_atomic(string $f, string $raw, bool $soft = false): bool {
  $tmp = $f . '.tmp';
  if (write_tmp($tmp, $raw)) { if (@rename($tmp, $f)) return true; @unlink($tmp); }
  if ($soft) return false;
  full();
}
function full(): never { fel(507, 'disk', 'Servern kunde inte spara – utrymmet på servern kan vara slut. Inget har ändrats i kontot, och boken finns kvar på din enhet.'); }

/* Läs-ändra-skriv en JSON-fil under lås. $fn får datan (eller null) och returnerar [ny data eller null för oförändrat, svar]
   och ev. en tredje: en funktion som körs när den nya filen är färdigskriven men innan den gäller (0.21.2, boken i 'put').
   Filen byts ut i stället för att skrivas på plats, så att full disk aldrig ger en halv fil. Eftersom låset sitter på
   filen kontrolleras efter låsningen att den inte hann bytas ut under väntan. $soft: strunta i en ändring som inte går att spara. */
function locked_json(string $file, callable $fn, bool $soft = false): mixed {
  for ($i = 0; ; $i++) {
    $fp = @fopen($file, 'c+');
    if (!$fp || !flock($fp, LOCK_EX)) fel(500, 'storage', 'Servern kunde inte låsa en fil.');
    clearstatcache(true, $file);
    $nu = @stat($file);
    if ($nu && $nu['ino'] === fstat($fp)['ino']) break;
    flock($fp, LOCK_UN); fclose($fp);
    if ($i > 200) fel(503, 'busy', 'Servern är upptagen. Försök igen om en stund.');
  }
  $raw = stream_get_contents($fp);
  $data = $raw ? json_decode($raw, true) : null;
  try {
    $res = $fn($data); [$ny, $ret] = $res;
    if ($ny !== null) {
      $tmp = $file . '.tmp';
      if (write_tmp($tmp, json_encode($ny, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES))) {
        if (isset($res[2])) $res[2]();
        if (!rename($tmp, $file)) full();
      } elseif (!$soft) full();
    }
  } finally { flock($fp, LOCK_UN); fclose($fp); }
  return $ret;
}
function read_json(string $file): ?array {
  if (!is_file($file)) return null;
  $fp = fopen($file, 'r'); flock($fp, LOCK_SH); $raw = stream_get_contents($fp); flock($fp, LOCK_UN); fclose($fp);
  $d = json_decode((string)$raw, true);
  return is_array($d) ? $d : null;
}

/* ---------- begränsning av försök ---------- */
/* Ett försök räknas innan det prövas och räknas bort om det lyckas (0.21.2) – så kan många samtidiga försök inte
   smita förbi gränsen. För ett konto räknas försöken per avsändare (FAIL_ACCOUNT), med ett högre gemensamt tak
   (FAIL_TOTAL): den som gissar från en annan adress låser inte ute kontots ägare. En inloggad enhet (giltig token)
   har en egen räknare i stället för kontots. IPv6 räknas per nät (/64). */
function client_key(): string {
  $ip = (string)($_SERVER['REMOTE_ADDR'] ?? ''); $b = @inet_pton($ip);
  if ($b !== false && strlen($b) === 16 && !str_starts_with($b, str_repeat("\0", 10) . "\xff\xff")) $ip = bin2hex(substr($b, 0, 8));
  return 'ip|' . substr(hash_hmac('sha256', $ip, secret()), 0, 24);
}
function acc_limits(string $id): array { return ['acc|' . $id . '|' . client_key() => FAIL_ACCOUNT, 'acc|' . $id => FAIL_TOTAL]; }
function tok_limits(string $id, string $th): array { return ['tok|' . $id . '|' . substr($th, 0, 24) => FAIL_ACCOUNT]; }
function rate_clean(mixed $d): array {
  $d = is_array($d) ? $d : []; $nu = time();
  foreach ($d as $k => $tider) { $tider = array_values(array_filter((array)$tider, fn($t) => $t > $nu - FAIL_WINDOW)); if ($tider) $d[$k] = $tider; else unset($d[$k]); }
  return $d;
}
function guard(): void {
  if (count(rate_clean(read_json(dpath('rate.json')))[client_key()] ?? []) >= FAIL_IP) slow_down();
}
function slow_down(): never { fel(429, 'slow_down', 'För många misslyckade försök. Vänta en kvart och försök igen.'); }
/* Räkna ett försök, eller svara 429 om någon gräns är nådd */
function attempt(array $limits = []): array {
  $limits += [client_key() => FAIL_IP];
  $ok = locked_json(dpath('rate.json'), function ($d) use ($limits) {
    $d = rate_clean($d);
    foreach ($limits as $k => $max) if (count($d[$k] ?? []) >= $max) return [null, false];
    foreach ($limits as $k => $_) $d[$k][] = time();
    return [$d, true];
  });
  if (!$ok) slow_down();
  return array_keys($limits);
}
function passed(array $keys): void {
  locked_json(dpath('rate.json'), function ($d) use ($keys) {
    $d = rate_clean($d);
    foreach ($keys as $k) if (isset($d[$k])) { array_pop($d[$k]); if (!$d[$k]) unset($d[$k]); }
    return [$d, null];
  }, true);
}

/* ---------- konton och inloggning ---------- */
function acc_file(string $id): string { return acc_dir($id) . '/account.json'; }
function token_hash(string $t): string { return hash('sha256', $t); }
function new_token(array &$acc, string $device): string {
  $t = rtrim(strtr(base64_encode(random_bytes(32)), '+/', '-_'), '=');
  $nu = time();
  $acc['tokens'] = array_values(array_filter($acc['tokens'] ?? [], fn($x) => $x['used'] > $nu - TOKEN_DAYS * 86400));
  usort($acc['tokens'], fn($a, $b) => $b['used'] <=> $a['used']);
  $acc['tokens'] = array_slice($acc['tokens'], 0, MAX_TOKENS - 1);
  $acc['tokens'][] = ['h' => token_hash($t), 'device' => mb_substr($device, 0, 60), 'created' => $nu, 'used' => $nu];
  return $t;
}
/* Kräver giltig token. Returnerar [kontots id, kontot]. Uppdaterar 'used' högst en gång i timmen. */
function auth(): array {
  // Egen rubrik i första hand: Apache med PHP som CGI/FPM tar ofta bort Authorization.
  $h = $_SERVER['HTTP_X_SISYFOS_TOKEN'] ?? $_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? '';
  if (!preg_match('/^(?:Bearer\s+)?([A-Za-z0-9_-]{20,100})\.([0-9a-f]{40})$/', trim($h), $m)) fel(401, 'auth', 'Inte inloggad.');
  [, $tok, $id] = $m;
  $f = acc_file($id);
  if (!is_file($f)) fel(401, 'auth', 'Inloggningen gäller inte längre.');
  $th = token_hash($tok);
  $acc = locked_json($f, function ($acc) use ($th) {
    if (!is_array($acc)) return [null, null];
    $nu = time();
    foreach ($acc['tokens'] ?? [] as $i => $t) {
      if (hash_equals($t['h'], $th) && $t['used'] > $nu - TOKEN_DAYS * 86400) {
        if ($t['used'] < $nu - 3600) { $acc['tokens'][$i]['used'] = $nu; return [$acc, $acc]; }
        return [null, $acc];
      }
    }
    return [null, null];
  }, true);
  if (!$acc) fel(401, 'auth', 'Inloggningen gäller inte längre.');
  $acc['_token'] = $th;
  return [$id, $acc];
}
function public_acc(array $acc): array {
  return ['email' => $acc['email'], 'created' => $acc['created'], 'rev' => $acc['rev'] ?? 0, 'saved' => $acc['saved'] ?? null,
          'size' => $acc['size'] ?? 0, 'used' => usage($acc), 'quota' => QUOTA, 'vault' => $acc['vault'], 'orgs' => acc_orgs($acc), 'moved' => $acc['moved'] ?? null];
}
/* Den egna boken har flyttat till en organisation (0.16.1) – en enhet som fortfarande synkar den får veta vart */
function not_moved(array $acc): void {
  if (!empty($acc['moved']) && !isset($_GET['org'])) fel(409, 'moved', 'Boken har flyttat till en organisation.', ['org' => org_brief($acc['moved'], array_values(array_filter($acc['orgs'] ?? [], fn($o) => $o['id'] === $acc['moved']))[0]['pid'] ?? '')]);
}
function usage(array $acc): int { return (int)($acc['size'] ?? 0) + array_sum(array_column($acc['history'] ?? [], 'size')); }
function fake_salt(string $email): string { return base64_encode(substr(hash_hmac('sha256', 'salt|' . $email, secret(), true), 0, 16)); }
function config(): array { static $c = null; if ($c === null) { $f = __DIR__ . '/api-config.php'; $c = is_file($f) ? (array)(include $f) : []; } return $c; }
function is_admin(): bool {
  // Klienten skickar nyckeln URL-kodad (från 0.13.1), så att å, ä, ö och andra tecken kommer fram som UTF-8.
  $k = trim(rawurldecode((string)($_SERVER['HTTP_X_SISYFOS_ADMIN'] ?? '')));
  $want = (string)(config()['admin'] ?? '');
  return $want !== '' && $k !== '' && hash_equals($want, hash('sha256', $k));
}
function require_admin(): void {
  if (is_admin()) return;
  attempt();
  fel(403, 'admin', (config()['admin'] ?? '') === '' ? 'Ingen adminnyckel är satt på servern.' : 'Fel adminnyckel.');
}
function rmtree(string $dir): void {
  if (!is_dir($dir)) return;
  foreach (scandir($dir) as $f) { if ($f === '.' || $f === '..') continue; $p = "$dir/$f"; is_dir($p) ? rmtree($p) : unlink($p); }
  rmdir($dir);
}
function dummy_hash(): string {
  $f = dpath('dummy.hash');
  $h = @file_get_contents($f);
  if (!$h || !str_starts_with($h, '$')) { $h = password_hash(bin2hex(random_bytes(16)), PASSWORD_DEFAULT); file_put_contents($f, $h, LOCK_EX); }
  return $h;
}
function invites_file(): string { return dpath('invites.json'); }
function code_norm(mixed $k): string { return strtoupper(preg_replace('/[^A-Za-z0-9]/', '', (string)$k)); }
function code_show(string $k): string { return substr($k, 0, 5) . '-' . substr($k, 5); }
function code_new(): string { $alfa = '23456789ABCDEFGHJKMNPQRSTVWXYZ'; $k = ''; for ($i = 0; $i < 10; $i++) $k .= $alfa[random_int(0, strlen($alfa) - 1)]; return $k; }
/* Förbruka en inbjudningskod av ett visst slag ('account' – nytt konto, 'org' – ny organisation, 'member' – medarbetare
   i en organisation). Returnerar koden eller null. Koder utan slag är kontokoder (0.13.0). */
function use_code(string $kod, array $kinds, string $who): ?array {
  return locked_json(invites_file(), function ($inv) use ($kod, $kinds, $who) {
    $inv = is_array($inv) ? $inv : [];
    $k = $inv[$kod] ?? null;
    if (!$k || !in_array($k['kind'] ?? 'account', $kinds, true) || ($k['used'] ?? 0) >= ($k['max'] ?? 1) || (isset($k['until']) && $k['until'] < time())) return [null, null];
    $inv[$kod]['used'] = ($k['used'] ?? 0) + 1;
    $inv[$kod]['by'][] = ['at' => time(), 'acc' => substr(hash('sha256', $who), 0, 8)];
    return [$inv, $inv[$kod] + ['code' => $kod]];
  });
}
function give_back(string $kod): void {
  locked_json(invites_file(), function ($inv) use ($kod) { if (!isset($inv[$kod])) return [null, null]; $inv[$kod]['used']--; array_pop($inv[$kod]['by']); return [$inv, null]; });
}

/* ---------- organisationer (0.16.1, etapp 4) ----------
   En organisation är en bok som flera personer delar. Boken ligger i delar (claude/etapp4.md): reg (registret),
   adm (fakturor), card.<person> och log.<person>. Varje del är krypterad på enheten till sina läsare och signerad av
   sin skribent – servern ser bara vem som skrev den och till vilka den är krypterad (nycklarna i 'to').
   Servern ser till att rätt person skriver varje del: reg, adm och korten skrivs av organisationens admin, en tidlogg
   av personen själv (eller av admin så länge personen inte har skrivit den själv – innan personen gått med).
     org/<id>/org.json      { v, id, book, name, created, rev, saved, size, members{pid: {acc, email, role, joined, keys?, wrote}}, parts{namn: {rev, by, size, saved}} }
     org/<id>/p-<namn>.json delen som den skickades
     org/<id>/env-<konto>.json  kontots omslag: valvet, nyckelringen (låst med kontots boknyckel) och stubben
   Kontot: orgs[] = [{id, pid, role}]. moved = organisationen som kontots egen bok flyttade till. */
function org_dir(string $oid): string { return dpath('org/' . $oid); }
function org_file(string $oid): string { return org_dir($oid) . '/org.json'; }
function part_ok(mixed $n): bool { return is_string($n) && (bool)preg_match('/^(reg|adm|(card|log)\.[A-Za-z0-9_-]{1,40})$/', $n); }
function pid_ok(mixed $p): bool { return is_string($p) && (bool)preg_match('/^[A-Za-z0-9_-]{1,40}$/', $p); }
function org_usage(array $org): int { return array_sum(array_column($org['parts'] ?? [], 'size')); }
/* Organisationen som begäran gäller (&org=<id>) – kontot måste vara medlem. Returnerar [id, pid, roll, org]. */
function org_ctx(array $acc, bool $need = true): ?array {
  $oid = (string)($_GET['org'] ?? '');
  if ($oid === '') { if ($need) fel(400, 'org', 'Organisationen saknas.'); return null; }
  if (!preg_match('/^[0-9a-f]{20}$/', $oid)) fel(400, 'org', 'Felaktig organisation.');
  $m = null; foreach ($acc['orgs'] ?? [] as $o) if ($o['id'] === $oid) $m = $o;
  $org = read_json(org_file($oid));
  if (!$m || !$org || ($org['members'][$m['pid']]['acc'] ?? '') !== acc_id($acc['email'])) fel(403, 'not_member', 'Du är inte med i organisationen längre.');
  return [$oid, $m['pid'], $org['members'][$m['pid']]['role'], $org];
}
function org_brief(string $oid, string $pid): ?array {
  $org = read_json(org_file($oid)); if (!$org || !isset($org['members'][$pid])) return null;
  return ['id' => $oid, 'name' => $org['name'], 'pid' => $pid, 'role' => $org['members'][$pid]['role'], 'members' => count($org['members'])];
}
function acc_orgs(array $acc): array { $ut = []; foreach ($acc['orgs'] ?? [] as $o) { $b = org_brief($o['id'], $o['pid']); if ($b) $ut[] = $b; } return $ut; }
/* Vad appen behöver veta om organisationen. Admin ser medlemmarnas e-post, nycklar och öppna inbjudningar. */
function org_public(string $oid, array $org, string $pid, string $role): array {
  $admin = $role === 'admin'; $mem = [];
  foreach ($org['members'] as $p => $m) $mem[] = ['pid' => (string)$p, 'role' => $m['role'], 'joined' => $m['joined'], 'wrote' => !empty($m['wrote'])]
    + ($admin ? ['email' => $m['email'], 'keys' => $m['keys'] ?? null] : []);
  $inv = [];
  if ($admin) foreach (read_json(invites_file()) ?? [] as $k => $v)
    if (($v['kind'] ?? '') === 'member' && ($v['org'] ?? '') === $oid && ($v['used'] ?? 0) < ($v['max'] ?? 1) && ($v['until'] ?? 0) > time())
      $inv[] = ['code' => code_show($k), 'pid' => $v['pid'], 'note' => $v['note'] ?? '', 'until' => $v['until']];
  return ['id' => $oid, 'name' => $org['name'], 'book' => $org['book'], 'pid' => $pid, 'role' => $role, 'max' => ORG_MAX, 'created' => $org['created'],
          'members' => $mem, 'invites' => $inv, 'wrote' => array_values(array_map('strval', array_keys(array_filter($org['members'], fn($m) => !empty($m['wrote'])))))];
}
/* Lägg till en medlem (under organisationens lås). Returnerar felkod eller null. */
function org_join(string $oid, string $pid, string $accId, string $email, string $role): ?string {
  if (!is_file(org_file($oid))) return 'none';
  $r = locked_json(org_file($oid), function ($org) use ($pid, $accId, $email, $role) {
    if (!is_array($org)) return [null, 'none'];
    foreach ($org['members'] as $m) if ($m['acc'] === $accId) return [null, 'already'];
    if (isset($org['members'][$pid])) return [null, 'taken'];
    if (count($org['members']) >= ORG_MAX) return [null, 'full'];
    $org['members'][$pid] = ['acc' => $accId, 'email' => $email, 'role' => $role, 'joined' => time(), 'wrote' => false];
    return [$org, null];
  });
  if ($r) return $r;
  locked_json(acc_file($accId), function ($acc) use ($oid, $pid, $role) { $acc['orgs'] = array_values(array_filter($acc['orgs'] ?? [], fn($o) => $o['id'] !== $oid)); $acc['orgs'][] = ['id' => $oid, 'pid' => $pid, 'role' => $role]; return [$acc, null]; });
  return null;
}
function org_join_fail(string $kod, string $why): never {
  give_back($kod);
  fel($why === 'full' ? 409 : 400, 'org_' . $why, ['none' => 'Organisationen finns inte längre.', 'already' => 'Kontot är redan med i organisationen.', 'taken' => 'Personen har redan ett konto i organisationen.', 'full' => 'Organisationen har redan ' . ORG_MAX . ' medlemmar.'][$why] ?? 'Det gick inte att gå med.');
}
/* Ta bort en medlem: ur organisationen, ur kontots lista och kontots omslag */
function org_drop(string $oid, string $pid): ?string {
  $acc = locked_json(org_file($oid), function ($org) use ($pid) {
    if (!is_array($org) || !isset($org['members'][$pid])) return [null, null];
    $a = $org['members'][$pid]['acc']; unset($org['members'][$pid]);
    return [$org, $a];
  });
  if (!$acc) return null;
  if (is_file(acc_file($acc))) locked_json(acc_file($acc), function ($x) use ($oid) { if (!is_array($x)) return [null, null]; $x['orgs'] = array_values(array_filter($x['orgs'] ?? [], fn($o) => $o['id'] !== $oid)); if (($x['moved'] ?? '') === $oid) unset($x['moved']); return [$x, null]; });
  @unlink(org_dir($oid) . "/env-$acc.json");
  return $acc;
}
function org_remove_all(string $oid): void {
  $org = read_json(org_file($oid)); if (!$org) return;
  foreach (array_keys($org['members']) as $p) org_drop($oid, (string)$p);
  locked_json(invites_file(), function ($inv) use ($oid) { $inv = is_array($inv) ? $inv : []; foreach ($inv as $k => $v) if (($v['org'] ?? '') === $oid) unset($inv[$k]); return [$inv, null]; });
  rmtree(org_dir($oid));
}
function check_env(mixed $e): array {
  if (!is_array($e) || !isset($e['data']['iv'], $e['data']['ct']) || !is_array($e['keys'] ?? null)) fel(400, 'format', 'Omslaget är ofullständigt.');
  if (strlen(json_encode($e)) > 32768) fel(400, 'format', 'Omslaget är för stort.');
  return ['vault' => $e['vault'] ?? null, 'zip' => $e['zip'] ?? null, 'keys' => $e['keys'], 'data' => $e['data']];
}
function check_pubkeys(mixed $k): array {
  if (!is_array($k) || !isset($k['enc']['x'], $k['enc']['y'], $k['sig']['x'], $k['sig']['y'], $k['fp'], $k['at'])) fel(400, 'keys', 'Nycklarna är ofullständiga.');
  if (strlen(json_encode($k)) > 4096) fel(400, 'keys', 'Nycklarna är för stora.');
  $j = fn($x) => ['kty' => (string)($x['kty'] ?? 'EC'), 'crv' => (string)($x['crv'] ?? 'P-256'), 'x' => (string)$x['x'], 'y' => (string)$x['y']];
  return ['enc' => $j($k['enc']), 'sig' => $j($k['sig']), 'at' => (string)$k['at'], 'fp' => (string)$k['fp']];
}

/* ---------- åtgärder ---------- */
$metod = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$a = (string)($_GET['a'] ?? 'status');
if ($metod === 'OPTIONS') fel(405, 'method', 'Bara samma ursprung.');
$post = $metod === 'POST';
$need = fn() => $post || fel(405, 'method', 'Endast POST.');

switch ($a) {

case 'status': {
  [$mode] = data_dir(); secret();
  svar(200, ['api' => API_VERSION, 'php' => PHP_VERSION, 'storage' => $mode, 'quota' => QUOTA,
             'admin' => (config()['admin'] ?? '') !== '', 'register' => 'invite', 'orgs' => ORG_MAX]);
}

/* Salt och varv för att räkna fram inloggningshemligheten. Okända adresser får ett falskt men stabilt salt. */
case 'kdf': {
  $need(); $in = json_in(); $email = email_norm($in['email'] ?? '');
  $acc = read_json(acc_file(acc_id($email)));
  svar(200, ['kdf' => $acc ? $acc['vault']['kdf'] : ['name' => KDF_NAME, 'iter' => KDF_ITER, 'salt' => fake_salt($email)]]);
}

case 'register': {
  $need(); guard(); $in = json_in();
  $email = email_norm($in['email'] ?? '');
  $login = b64ok($in['login'] ?? '', 32);
  $vault = check_vault($in['vault'] ?? null);
  $kod = code_norm($in['invite'] ?? '');
  if ($kod === '') fel(400, 'invite', 'Inbjudningskoden saknas.');
  $id = acc_id($email);
  $proof = isset($in['proof']) ? b64ok($in['proof'], 32) : null;
  // Förbruka koden först (under lås), lämna tillbaka den om kontot redan finns. En medarbetares kod (0.16.1)
  // skapar kontot och lägger in det i organisationen. Koden prövas innan något sägs om adressen (0.20.1, B5) –
  // utan giltig kod går det inte att ta reda på om en adress har konto.
  $okKod = use_code($kod, ['account', 'member'], $email);
  if (!$okKod) {
    attempt();
    // Svaret på en lyckad registrering kom aldrig fram (0.21.2, B7): koden är förbrukad av just den här adressen – säg att
    // kontot finns, så att appen kan logga in med de nycklar den redan har. Den som inte har koden får inte veta något.
    $by = read_json(invites_file())[$kod]['by'] ?? [];
    if (is_file(acc_file($id)) && in_array(substr(hash('sha256', $email), 0, 8), array_column($by, 'acc'), true)) fel(409, 'exists', 'Det finns redan ett konto med den e-postadressen. Logga in i stället.');
    fel(403, 'invite', 'Inbjudningskoden gäller inte.');
  }
  $dir = acc_dir($id);
  if (is_dir($dir) && is_file(acc_file($id))) {
    give_back($kod);
    fel(409, 'exists', 'Det finns redan ett konto med den e-postadressen. Logga in i stället.');
  }
  if (!is_dir($dir)) mkdir($dir, 0700);
  $device = (string)($in['device'] ?? '');
  $tok = locked_json(acc_file($id), function ($acc) use ($email, $login, $vault, $kod, $device, $proof) {
    if (is_array($acc)) return [null, null];
    $acc = ['v' => 1, 'email' => $email, 'created' => time(), 'invite' => $kod, 'login' => password_hash($login, PASSWORD_DEFAULT),
            'vault' => $vault, 'rev' => 0, 'saved' => null, 'size' => 0, 'history' => [], 'tokens' => [], 'orgs' => []];
    if ($proof !== null) $acc['proof'] = password_hash($proof, PASSWORD_DEFAULT);
    $t = new_token($acc, $device);
    return [$acc, $t];
  });
  if (!$tok) { give_back($kod); fel(409, 'exists', 'Det finns redan ett konto med den e-postadressen. Logga in i stället.'); }
  $org = null;
  if (($okKod['kind'] ?? '') === 'member') {
    $why = org_join($okKod['org'], $okKod['pid'], $id, $email, 'member');
    if ($why) { rmtree($dir); org_join_fail($kod, $why); }
    $org = org_brief($okKod['org'], $okKod['pid']);
  }
  svar(201, ['token' => "$tok.$id", 'org' => $org] + public_acc(read_json(acc_file($id))));
}

case 'login': {
  $need(); $in = json_in();
  $email = email_norm($in['email'] ?? '');
  $login = b64ok($in['login'] ?? '', 32);
  $id = acc_id($email); $try = attempt(acc_limits($id));
  $f = acc_file($id);
  if (!is_file($f)) { password_verify($login, dummy_hash()); fel(401, 'login', 'Fel e-postadress eller lösenord.'); }
  $device = (string)($in['device'] ?? '');
  $proof = isset($in['proof']) ? b64ok($in['proof'], 32) : null;
  $res = locked_json($f, function ($acc) use ($login, $device, $proof) {
    if (!is_array($acc) || !password_verify($login, $acc['login'])) return [null, null];
    if (password_needs_rehash($acc['login'], PASSWORD_DEFAULT)) $acc['login'] = password_hash($login, PASSWORD_DEFAULT);
    // Bevis på boknyckeln (0.20.1): sparas första gången, efter en riktig inloggning
    if ($proof !== null && empty($acc['proof'])) $acc['proof'] = password_hash($proof, PASSWORD_DEFAULT);
    $t = new_token($acc, $device);
    return [$acc, [$t, $acc]];
  });
  if (!$res) fel(401, 'login', 'Fel e-postadress eller lösenord.');
  passed($try);
  svar(200, ['token' => "{$res[0]}.$id"] + public_acc($res[1]));
}

case 'info': {
  [, $acc] = auth();
  $dev = ['devices' => array_map(fn($t) => ['device' => $t['device'], 'created' => $t['created'], 'used' => $t['used'], 'this' => $t['h'] === $acc['_token']], $acc['tokens'])];
  $c = org_ctx($acc, false);
  if (!$c) { not_moved($acc); svar(200, public_acc($acc) + $dev); }
  [$oid, $pid, $role, $org] = $c;
  // Med en organisation gäller dess version och utrymme; kontot har kvar valvet och enheterna
  svar(200, ['rev' => $org['rev'], 'saved' => $org['saved'], 'size' => org_usage($org), 'used' => org_usage($org), 'quota' => ORG_QUOTA, 'org' => org_public($oid, $org, $pid, $role)] + public_acc($acc) + $dev);
}

/* Hämta boken (eller en tidigare version med &rev=N). Svarar med filen som den är.
   Med &org= (0.16.1): kontots omslag och de delar som är krypterade till personen, i samma form som en fil version 2. */
case 'get': {
  [$id, $acc] = auth();
  $c = org_ctx($acc, false);
  if ($c) {
    [$oid, $pid, $role, $org] = $c; $dir = org_dir($oid);
    $env = read_json("$dir/env-$id.json") ?? [];
    $parts = [];
    foreach ($org['parts'] as $n => $meta) {
      $p = read_json("$dir/p-$n.json");
      if ($p && isset($p['to'][$pid])) $parts[$n] = $p;
    }
    $ut = ['format' => 'sisyfos-krypterad', 'version' => 2, 'app' => 'server', 'saved' => $org['saved'] ? gmdate('c', $org['saved']) : null,
           'vault' => $env['vault'] ?? $acc['vault'], 'zip' => $env['zip'] ?? null, 'org' => $org['book'], 'me' => $pid,
           'keys' => (object)($env['keys'] ?? []), 'parts' => (object)$parts, 'data' => $env['data'] ?? null,
           'srv' => ['rev' => $org['rev'], 'role' => $role, 'wrote' => org_public($oid, $org, $pid, $role)['wrote']]];
    header('X-Sisyfos-Rev: ' . $org['rev']); header('X-Sisyfos-Head: ' . $org['rev']);
    http_response_code(200); echo json_encode($ut, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit;
  }
  not_moved($acc);
  $rev = isset($_GET['rev']) ? (int)$_GET['rev'] : (int)$acc['rev'];
  if ($rev === 0 || ($rev !== (int)$acc['rev'] && !in_array($rev, array_column($acc['history'], 'rev'), true))) fel(404, 'none', 'Det finns ingen sparad bok' . ($rev ? " med version $rev." : ' än.'));
  $f = acc_dir($id) . ($rev === (int)$acc['rev'] ? '/book.sisyfos' : "/hist-$rev.sisyfos");
  $raw = @file_get_contents($f);
  if ($raw === false) fel(404, 'none', 'Filen saknas på servern.');
  header('X-Sisyfos-Rev: ' . $rev);
  header('X-Sisyfos-Head: ' . (int)$acc['rev']);
  http_response_code(200); echo $raw; exit;
}

case 'history': {
  [, $acc] = auth();
  if ($c = org_ctx($acc, false)) svar(200, ['rev' => $c[3]['rev'], 'saved' => $c[3]['saved'], 'size' => org_usage($c[3]), 'history' => [], 'org' => true]);
  svar(200, ['rev' => $acc['rev'], 'saved' => $acc['saved'], 'size' => $acc['size'], 'history' => array_reverse($acc['history'])]);
}

/* Spara boken. Kräver If-Match med den version enheten senast såg (0 = ingen bok än). Vid krock: 409 med serverns version.
   Med &org= (0.16.1): filen innehåller bara de delar enheten skriver. Varje del kontrolleras mot medlemmens roll och
   sparas för sig; krock bara om någon av just de delarna har ändrats sedan basversionen. behind = andra delar har ändrats. */
case 'put': {
  $need(); [$id, $acc] = auth();
  $match = trim((string)($_SERVER['HTTP_X_SISYFOS_BASE'] ?? $_SERVER['HTTP_IF_MATCH'] ?? ''), " \"");
  if ($match === '' || !ctype_digit($match)) fel(428, 'if_match', 'If-Match saknas.');
  $raw = body(MAX_BOOK);
  $fil = json_decode($raw, true);
  if (!is_array($fil) || ($fil['format'] ?? '') !== 'sisyfos-krypterad' || !isset($fil['data']['iv'], $fil['data']['ct'], $fil['vault']['id'])) fel(400, 'format', 'Servern tar bara emot krypterade böcker.');
  if ($c = org_ctx($acc, false)) {
    [$oid, $pid] = $c; $dir = org_dir($oid);
    if ($fil['vault']['id'] !== $acc['vault']['id']) fel(409, 'vault', 'Boken är krypterad med en annan nyckel än kontots. Logga in igen.');
    $parts = is_array($fil['parts'] ?? null) ? $fil['parts'] : [];
    foreach ($parts as $n => $p) {
      if (!part_ok($n) || !is_array($p) || !isset($p['iv'], $p['ct'], $p['sig'], $p['epk']) || !is_array($p['to'] ?? null) || !$p['to']) fel(400, 'format', "Delen $n är ofullständig.");
      if (($p['by'] ?? '') !== $pid) fel(403, 'writer', "Delen $n är inte skriven av dig.");
    }
    $env = check_env($fil);
    $res = locked_json(org_file($oid), function ($org) use ($parts, $pid, $match, $dir) {
      $role = $org['members'][$pid]['role'] ?? '';
      foreach ($parts as $n => $p) {
        $log = str_starts_with($n, 'log.') ? substr($n, 4) : null;
        $okW = $log !== null ? ($log === $pid || ($role === 'admin' && empty($org['members'][$log]['wrote']))) : $role === 'admin';
        if (!$okW) return [null, ['writer', $n]];
        if (($org['parts'][$n]['rev'] ?? 0) > (int)$match) return [null, ['conflict', $org]];
      }
      $sizes = []; foreach ($parts as $n => $p) $sizes[$n] = strlen(json_encode($p, JSON_UNESCAPED_SLASHES));
      $total = org_usage(['parts' => array_diff_key($org['parts'], $parts)]) + array_sum($sizes);
      if ($total > ORG_QUOTA) return [null, ['quota', $org]];
      $behind = false; foreach ($org['parts'] as $n => $m) if (!isset($parts[$n]) && $m['rev'] > (int)$match) $behind = true;
      if (!$parts) return [null, ['ok', $org, $behind]];
      $rev = $org['rev'] + 1; $nu = time();
      foreach ($parts as $n => $p) {
        write_atomic("$dir/p-$n.json", json_encode($p, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
        $org['parts'][$n] = ['rev' => $rev, 'by' => $pid, 'size' => $sizes[$n], 'saved' => $nu];
        if ($n === "log.$pid") $org['members'][$pid]['wrote'] = true;
      }
      $org['rev'] = $rev; $org['saved'] = $nu; $org['size'] = org_usage($org);
      return [$org, ['ok', $org, $behind]];
    });
    if ($res[0] === 'writer') fel(403, 'writer', "Du får inte skriva delen {$res[1]}.");
    if ($res[0] === 'conflict') fel(409, 'conflict', 'Boken har ändrats från en annan enhet.', ['rev' => $res[1]['rev'], 'saved' => $res[1]['saved']]);
    if ($res[0] === 'quota') fel(413, 'quota', 'Organisationens utrymme räcker inte.');
    $org = $res[1];
    write_atomic("$dir/env-$id.json", json_encode($env, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
    svar(200, ['rev' => $org['rev'], 'saved' => $org['saved'], 'size' => org_usage($org), 'used' => org_usage($org), 'quota' => ORG_QUOTA, 'behind' => $res[2]]);
  }
  not_moved($acc);
  $dir = acc_dir($id); $size = strlen($raw);
  $res = locked_json(acc_file($id), function ($acc) use ($match, $raw, $size, $dir, $fil) {
    if ((int)$match !== (int)$acc['rev']) return [null, ['conflict', $acc]];
    if ($fil['vault']['id'] !== $acc['vault']['id']) return [null, ['vault', $acc]];
    // Skriv boken först, till en tillfällig fil (0.21.2, A2). Går det inte ändras ingenting. Bytet sker när kontofilen också
    // är färdigskriven: nuvarande bok till historiken, den nya på plats, och gamla versioner bort så att kvoten räcker.
    $tmp = "$dir/book.tmp"; if (!write_tmp($tmp, $raw)) return [null, ['disk', $acc]];
    $flytt = null; $bort = [];
    if ($acc['rev'] > 0 && is_file("$dir/book.sisyfos")) {
      $flytt = "$dir/hist-{$acc['rev']}.sisyfos";
      $acc['history'][] = ['rev' => $acc['rev'], 'saved' => $acc['saved'], 'size' => $acc['size']];
    }
    while ($acc['history'] && (count($acc['history']) > KEEP_HISTORY || $size + array_sum(array_column($acc['history'], 'size')) > QUOTA)) {
      $old = array_shift($acc['history']); $bort[] = "$dir/hist-{$old['rev']}.sisyfos";
    }
    $acc['rev']++; $acc['saved'] = time(); $acc['size'] = $size;
    return [$acc, ['ok', $acc], function () use ($dir, $tmp, $flytt, $bort) {
      if ($flytt && !rename("$dir/book.sisyfos", $flytt)) full();
      if (!rename($tmp, "$dir/book.sisyfos")) { if ($flytt) @rename($flytt, "$dir/book.sisyfos"); full(); }
      foreach ($bort as $b) @unlink($b);
    }];
  });
  [$utfall, $acc] = $res;
  if ($utfall === 'disk') full();
  if ($utfall === 'conflict') fel(409, 'conflict', 'Boken har ändrats från en annan enhet.', ['rev' => $acc['rev'], 'saved' => $acc['saved']]);
  if ($utfall === 'vault') fel(409, 'vault', 'Boken är krypterad med en annan nyckel än kontots. Logga in igen.', ['rev' => $acc['rev']]);
  svar(200, ['rev' => $acc['rev'], 'saved' => $acc['saved'], 'size' => $acc['size'], 'used' => usage($acc), 'quota' => QUOTA]);
}

/* Nytt valv efter byte av lösenord eller återställningsnyckel. Med nytt lösenord skickas också ny inloggningshemlighet. */
/* Byte av valv och inloggning (lösenordsbyte, ny återställningsnyckel). Kräver mer än token (0.20.1, B4): den nuvarande
   inloggningshemligheten (old) eller beviset på boknyckeln (proof, sparat vid registrering eller inloggning) – den som
   bara kommit över en inloggad enhet ska inte kunna byta inloggning och låsa ute de andra. */
case 'vault': {
  $need(); [$id, $acc0] = auth(); $me = $acc0['_token']; $in = json_in();
  $vault = check_vault($in['vault'] ?? null);
  $login = isset($in['login']) ? b64ok($in['login'], 32) : null;
  $old = isset($in['old']) ? b64ok($in['old'], 32) : null;
  $proof = isset($in['proof']) ? b64ok($in['proof'], 32) : null;
  $others = !empty($in['logoutOthers']);
  $try = attempt(tok_limits($id, $me));
  $byOld = $old !== null && password_verify($old, $acc0['login']);
  $byProof = $proof !== null && !empty($acc0['proof']) && password_verify($proof, $acc0['proof']);
  if (!$byOld && !$byProof) {
    if ($old !== null || ($proof !== null && !empty($acc0['proof']))) fel(401, 'login', 'Fel lösenord.');
    passed($try);
    fel(403, 'reauth', 'Servern behöver lösenordet för att byta. Logga ut och in på webben på den här enheten och försök igen.');
  }
  passed($try);
  $ok = locked_json(acc_file($id), function ($acc) use ($vault, $login, $others, $me, $proof, $byOld) {
    if ($vault['id'] !== $acc['vault']['id']) return [null, false];
    if ($byOld && $proof !== null && empty($acc['proof'])) $acc['proof'] = password_hash($proof, PASSWORD_DEFAULT);
    if ($vault['kdf']['salt'] !== $acc['vault']['kdf']['salt'] && $login === null) return [null, false];
    $acc['vault'] = $vault;
    if ($login !== null) $acc['login'] = password_hash($login, PASSWORD_DEFAULT);
    if ($others) $acc['tokens'] = array_values(array_filter($acc['tokens'], fn($t) => hash_equals($t['h'], $me)));
    return [$acc, true];
  });
  if (!$ok) fel(400, 'vault', 'Valvet hör inte till kontot, eller så saknas den nya inloggningen.');
  // Omslagen i organisationerna bär samma valv (0.16.1)
  foreach ($acc0['orgs'] ?? [] as $o) { $f = org_dir($o['id']) . "/env-$id.json"; if (is_file($f)) locked_json($f, fn($e) => [is_array($e) ? ['vault' => $vault] + $e : null, null]); }
  svar(200);
}

/* Beviset på boknyckeln (0.20.1, B4) för ett konto som saknar det: kräver token och inloggningshemligheten. Sparas bara
   första gången – ett bevis som redan finns ändras inte. */
case 'proof': {
  $need(); [$id, $acc0] = auth(); $in = json_in();
  $login = b64ok($in['login'] ?? '', 32); $proof = b64ok($in['proof'] ?? '', 32);
  $try = attempt(tok_limits($id, $acc0['_token']));
  if (!password_verify($login, $acc0['login'])) fel(401, 'login', 'Fel lösenord.');
  passed($try);
  locked_json(acc_file($id), function ($acc) use ($proof) { if (!is_array($acc) || !empty($acc['proof'])) return [null, null]; $acc['proof'] = password_hash($proof, PASSWORD_DEFAULT); return [$acc, null]; });
  svar(200);
}

/* Glömt lösenordet (0.20.6). Steg 1: den del av valvet som är låst med återställningsnyckeln – utan lösenordsdelen,
   så att ingen kan gissa lösenordet ostört. Återställningsnyckeln är 160 slumpade bitar och går inte att gissa.
   Okända adresser får en falsk men stabil låda (som saltet i 'kdf') – svaret säger inte om adressen har konto. */
case 'rkbox': {
  $need(); guard(); $in = json_in(); $email = email_norm($in['email'] ?? '');
  $acc = read_json(acc_file(acc_id($email)));
  if ($acc && isset($acc['vault']['rk']['salt'], $acc['vault']['rk']['iv'], $acc['vault']['rk']['ct'])) {
    $v = $acc['vault'];
    svar(200, ['vault' => ['v' => $v['v'] ?? 1, 'id' => $v['id'], 'created' => null, 'rk' => $v['rk'], 'rkAt' => null]]);
  }
  $f = fn(string $vad, int $n) => base64_encode(substr(hash_hmac('sha512', "rk|$vad|" . $email, secret(), true), 0, $n));
  svar(200, ['vault' => ['v' => 1, 'id' => preg_replace('/[^A-Za-z0-9]/', '', $f('id', 9)), 'created' => null, 'rk' => ['salt' => $f('salt', 16), 'iv' => $f('iv', 12), 'ct' => $f('ct', 48)], 'rkAt' => null]]);
}

/* Steg 2: beviset på boknyckeln (räknat ur nyckeln som låstes upp med återställningsnyckeln) + ett nytt valv med nytt
   lösenord. Samma bevis som servern sparat sedan 0.20.1 vid registrering och inloggning. Valvet måste vara kontots
   (samma id och samma återställningsdel) – bara lösenordsdelen och inloggningen byts. Andra enheter loggas ut. */
case 'recover': {
  $need(); $in = json_in();
  $email = email_norm($in['email'] ?? '');
  $id = acc_id($email);
  $proof = b64ok($in['proof'] ?? '', 32);
  $login = b64ok($in['login'] ?? '', 32);
  $vault = check_vault($in['vault'] ?? null);
  $f = acc_file($id);
  $try = attempt(acc_limits($id));
  if (!is_file($f)) { password_verify($proof, dummy_hash()); fel(401, 'recover', 'Återställningsnyckeln stämmer inte för det kontot.'); }
  $device = (string)($in['device'] ?? '');
  $res = locked_json($f, function ($acc) use ($proof, $login, $vault, $device) {
    if (!is_array($acc)) return [null, ['nej']];
    // Utan sparat bevis går kontot inte att återställa – samma svar som fel bevis, så att svaret inte avslöjar något
    if (!password_verify($proof, empty($acc['proof']) ? dummy_hash() : $acc['proof']) || empty($acc['proof'])) return [null, ['nej']];
    if ($vault['id'] !== $acc['vault']['id'] || ($vault['rk'] ?? null) != ($acc['vault']['rk'] ?? null)) return [null, ['valv']];
    // rkbox lämnar inte ut valvets tidpunkter (0.21.2, B2 – de avslöjade att adressen har konto), så de tas härifrån
    foreach (['created', 'rkAt'] as $k) $vault[$k] = $acc['vault'][$k] ?? null;
    $acc['vault'] = $vault;
    $acc['login'] = password_hash($login, PASSWORD_DEFAULT);
    $acc['tokens'] = [];
    $t = new_token($acc, $device);
    return [$acc, ['ok', $t, $acc]];
  });
  if ($res[0] !== 'nej') passed($try);
  if ($res[0] === 'valv') fel(400, 'vault', 'Valvet hör inte till kontot.');
  if ($res[0] !== 'ok') fel(401, 'recover', 'Återställningsnyckeln stämmer inte för det kontot.');
  [, $tok, $acc] = $res;
  foreach ($acc['orgs'] ?? [] as $o) { $of = org_dir($o['id']) . "/env-$id.json"; if (is_file($of)) locked_json($of, fn($e) => [is_array($e) ? ['vault' => $vault] + $e : null, null]); }
  svar(200, ['token' => "$tok.$id"] + public_acc($acc));
}

case 'logout': {
  $need(); [$id, $acc] = auth(); $th = $acc['_token'];
  locked_json(acc_file($id), function ($acc) use ($th) { $acc['tokens'] = array_values(array_filter($acc['tokens'], fn($t) => !hash_equals($t['h'], $th))); return [$acc, null]; });
  svar(200);
}

/* Radera kontot och allt på servern. Kräver inloggningshemligheten igen. */
case 'delete': {
  $need(); [$id, $acc] = auth(); $in = json_in();
  $login = b64ok($in['login'] ?? '', 32);
  $try = attempt(tok_limits($id, $acc['_token']));
  if (!password_verify($login, $acc['login'])) fel(401, 'login', 'Fel lösenord.');
  passed($try);
  // Organisationer: en medarbetare går ur, en admin tar bort organisationen (med allt) – 0.16.1
  foreach ($acc['orgs'] ?? [] as $o) { if (($o['role'] ?? '') === 'admin') org_remove_all($o['id']); else org_drop($o['id'], $o['pid']); }
  rmtree(acc_dir($id));
  svar(200, ['deleted' => true]);
}

/* ---------- organisationer (0.16.1) ---------- */
/* Gör kontots bok till en organisation. Kräver en kod av slaget 'org' från serverns ägare. Kontot blir organisationens
   admin som personen pid i boken. Kontots egen bok på servern tas bort – boken finns nu i organisationen (moved). */
case 'orgCreate': {
  $need(); [$id, $acc] = auth(); $in = json_in(); guard();
  $book = (string)($in['book'] ?? ''); $name = mb_substr(trim((string)($in['name'] ?? '')), 0, 80); $pid = $in['pid'] ?? '';
  if (!preg_match('/^o[0-9A-Za-z_-]{1,40}$/', $book) || !pid_ok($pid) || $name === '') fel(400, 'format', 'Boken saknar organisation, namn eller person.');
  foreach ($acc['orgs'] ?? [] as $o) { $x = read_json(org_file($o['id'])); if ($x && $x['book'] === $book) fel(409, 'org_exists', 'Boken är redan en organisation.'); }
  $kod = code_norm($in['code'] ?? '');
  if (!use_code($kod, ['org'], $acc['email'])) { attempt(); fel(403, 'invite', 'Koden för en organisation gäller inte.'); }
  $oid = bin2hex(random_bytes(10)); mkdir(org_dir($oid), 0700, true);
  if (!write_atomic(org_file($oid), json_encode(['v' => 1, 'id' => $oid, 'book' => $book, 'name' => $name, 'created' => time(), 'rev' => 0, 'saved' => null, 'size' => 0, 'members' => (object)[], 'parts' => (object)[]]), true)) { give_back($kod); rmtree(org_dir($oid)); full(); }
  $why = org_join($oid, $pid, $id, $acc['email'], 'admin');
  if ($why) { rmtree(org_dir($oid)); org_join_fail($kod, $why); }
  $dir = acc_dir($id);
  locked_json(acc_file($id), function ($a) use ($oid, $dir) {
    @unlink("$dir/book.sisyfos"); foreach ($a['history'] ?? [] as $h) @unlink("$dir/hist-{$h['rev']}.sisyfos");
    $a['history'] = []; $a['size'] = 0; $a['moved'] = $oid;
    return [$a, null];
  });
  svar(201, ['org' => org_brief($oid, $pid)]);
}
/* Ett befintligt konto går med i en organisation med en medarbetarkod */
case 'orgJoin': {
  $need(); [$id, $acc] = auth(); $in = json_in(); guard();
  $kod = code_norm($in['code'] ?? '');
  $k = use_code($kod, ['member'], $acc['email']);
  if (!$k) { attempt(); fel(403, 'invite', 'Inbjudningskoden gäller inte.'); }
  $why = org_join($k['org'], $k['pid'], $id, $acc['email'], 'member');
  if ($why) org_join_fail($kod, $why);
  svar(200, ['org' => org_brief($k['org'], $k['pid'])]);
}
/* Medarbetarens offentliga nycklar (som admin tar in i registret) och kontots omslag med nyckelringen */
case 'orgKeys': {
  $need(); [$id, $acc] = auth(); [$oid, $pid] = org_ctx($acc); $in = json_in();
  $keys = check_pubkeys($in['keys'] ?? null); $env = check_env($in['env'] ?? null);
  $ok = locked_json(org_file($oid), function ($org) use ($pid, $keys) {
    $m = $org['members'][$pid];
    if (!empty($m['keys']) && $m['keys']['fp'] !== $keys['fp'] && !empty($m['wrote'])) return [null, false];
    $org['members'][$pid]['keys'] = $keys; return [$org, true];
  });
  if (!$ok) fel(409, 'keys', 'Du har redan nycklar i organisationen.');
  write_atomic(org_dir($oid) . "/env-$id.json", json_encode($env, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
  svar(200);
}
/* Organisationens admin bjuder in en person i boken (pid) – koden gäller ett konto */
case 'orgInvite': {
  $need(); [, $acc] = auth(); [$oid, , $role, $org] = org_ctx($acc); $in = json_in();
  if ($role !== 'admin') fel(403, 'org_admin', 'Bara organisationens admin kan bjuda in.');
  $pid = $in['pid'] ?? ''; if (!pid_ok($pid)) fel(400, 'format', 'Personen saknas.');
  if (isset($org['members'][$pid])) fel(409, 'org_taken', 'Personen har redan ett konto i organisationen.');
  $dagar = max(1, min(90, (int)($in['days'] ?? 30))); $note = mb_substr(trim((string)($in['note'] ?? '')), 0, 80);
  $kod = code_new();
  $ok = locked_json(invites_file(), function ($inv) use ($oid, $pid, $kod, $dagar, $note, $org) {
    $inv = is_array($inv) ? $inv : []; $open = 0;
    foreach ($inv as $k => $v) if (($v['kind'] ?? '') === 'member' && ($v['org'] ?? '') === $oid) {
      if ($v['pid'] === $pid) { unset($inv[$k]); continue; }  // en ny kod ersätter den förra till samma person
      if (($v['used'] ?? 0) < 1 && ($v['until'] ?? 0) > time()) $open++;
    }
    if (count($org['members']) + $open >= ORG_MAX) return [null, false];
    $inv[$kod] = ['kind' => 'member', 'org' => $oid, 'pid' => $pid, 'note' => $note, 'created' => time(), 'until' => time() + $dagar * 86400, 'max' => 1, 'used' => 0, 'by' => []];
    return [$inv, true];
  });
  if (!$ok) fel(409, 'org_full', 'Organisationen har redan ' . ORG_MAX . ' medlemmar och inbjudningar.');
  svar(201, ['code' => code_show($kod), 'pid' => $pid, 'until' => time() + $dagar * 86400]);
}
case 'orgUninvite': {
  $need(); [, $acc] = auth(); [$oid, , $role] = org_ctx($acc); $in = json_in();
  if ($role !== 'admin') fel(403, 'org_admin', 'Bara organisationens admin kan ta bort inbjudningar.');
  $kod = code_norm($in['code'] ?? '');
  $ok = locked_json(invites_file(), function ($inv) use ($kod, $oid) { if (($inv[$kod]['org'] ?? '') !== $oid) return [null, false]; unset($inv[$kod]); return [$inv, true]; });
  $ok ? svar(200) : fel(404, 'none', 'Koden finns inte.');
}
/* Ta bort en medarbetare ur organisationen. Admins enhet krypterar sedan om delarna utan personen. */
case 'orgRemove': {
  $need(); [, $acc] = auth(); [$oid, $me, $role] = org_ctx($acc); $in = json_in();
  if ($role !== 'admin') fel(403, 'org_admin', 'Bara organisationens admin kan ta bort medarbetare.');
  $pid = $in['pid'] ?? ''; if (!pid_ok($pid) || $pid === $me) fel(400, 'format', 'Du kan inte ta bort dig själv.');
  if (!org_drop($oid, $pid)) fel(404, 'none', 'Personen är inte med i organisationen.');
  locked_json(invites_file(), function ($inv) use ($oid, $pid) { $inv = is_array($inv) ? $inv : []; foreach ($inv as $k => $v) if (($v['org'] ?? '') === $oid && ($v['pid'] ?? '') === $pid) unset($inv[$k]); return [$inv, null]; });
  svar(200);
}

/* ---------- administratör ---------- */
case 'invite': {
  $need(); require_admin(); $in = json_in();
  $max = max(1, min(100, (int)($in['max'] ?? 1)));
  $dagar = max(1, min(365, (int)($in['days'] ?? 30)));
  $note = mb_substr(trim((string)($in['note'] ?? '')), 0, 80);
  $kind = ($in['kind'] ?? '') === 'org' ? 'org' : 'account';  // org: en kod som gör en bok till en organisation (0.16.1)
  $kod = code_new();
  locked_json(invites_file(), function ($inv) use ($kod, $max, $dagar, $note, $kind) {
    $inv = is_array($inv) ? $inv : [];
    $inv[$kod] = ['kind' => $kind, 'created' => time(), 'until' => time() + $dagar * 86400, 'max' => $max, 'used' => 0, 'note' => $note, 'by' => []];
    return [$inv, null];
  });
  svar(201, ['code' => code_show($kod), 'kind' => $kind, 'max' => $max, 'until' => time() + $dagar * 86400]);
}
case 'invites': {
  require_admin(); $inv = array_filter(read_json(invites_file()) ?? [], fn($v) => ($v['kind'] ?? 'account') !== 'member');
  svar(200, ['invites' => array_values(array_map(fn($k, $v) => ['code' => code_show((string)$k), 'kind' => $v['kind'] ?? 'account', 'note' => $v['note'] ?? '', 'max' => $v['max'], 'used' => $v['used'] ?? 0, 'until' => $v['until'] ?? null], array_keys($inv), $inv))]);
}
case 'uninvite': {
  $need(); require_admin(); $in = json_in(); $kod = strtoupper(preg_replace('/[^A-Za-z0-9]/', '', (string)($in['code'] ?? '')));
  $ok = locked_json(invites_file(), function ($inv) use ($kod) { if (!isset($inv[$kod])) return [null, false]; unset($inv[$kod]); return [$inv, true]; });
  $ok ? svar(200) : fel(404, 'none', 'Koden finns inte.');
}
case 'accounts': {
  require_admin(); $ut = [];
  foreach (glob(dpath('acc/*/account.json')) ?: [] as $f) {
    $acc = read_json($f); if (!$acc) continue;
    $ut[] = ['email' => $acc['email'], 'created' => $acc['created'], 'saved' => $acc['saved'], 'rev' => $acc['rev'], 'used' => usage($acc), 'devices' => count($acc['tokens'] ?? []), 'orgs' => count($acc['orgs'] ?? [])];
  }
  usort($ut, fn($a, $b) => strcmp($a['email'], $b['email']));
  $orgs = [];
  foreach (glob(dpath('org/*/org.json')) ?: [] as $f) {
    $o = read_json($f); if (!$o) continue;
    $adm = array_values(array_filter($o['members'], fn($m) => $m['role'] === 'admin'))[0]['email'] ?? '–';
    $orgs[] = ['name' => $o['name'], 'admin' => $adm, 'members' => count($o['members']), 'created' => $o['created'], 'saved' => $o['saved'], 'used' => org_usage($o)];
  }
  usort($orgs, fn($a, $b) => strcmp($a['name'], $b['name']));
  svar(200, ['accounts' => $ut, 'quota' => QUOTA, 'orgs' => $orgs, 'orgQuota' => ORG_QUOTA]);
}
case 'remove': {
  $need(); require_admin(); $in = json_in(); $id = acc_id(email_norm($in['email'] ?? ''));
  if (!is_file(acc_file($id))) fel(404, 'none', 'Kontot finns inte.');
  foreach (read_json(acc_file($id))['orgs'] ?? [] as $o) { if (($o['role'] ?? '') === 'admin') org_remove_all($o['id']); else org_drop($o['id'], $o['pid']); }
  rmtree(acc_dir($id)); svar(200, ['deleted' => true]);
}

default:
  fel(404, 'action', 'Okänd åtgärd.');
}
