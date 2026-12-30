<?php
/*
 * Tidfull – mottagare för synpunkter
 * Copyright (C) 2026 Agrell Arkitektur. Fri programvara under GNU GPL v3 eller senare.
 *
 * Tar emot ett formulär från Tidfull och skickar det vidare som e-post. Sparar ingenting:
 * inga meddelanden, inga IP-adresser, inga loggar. Det enda som skrivs till disk är en
 * gemensam räknare med tidsstämplar (utan något om avsändaren) som stoppar massutskick.
 *
 * Installation: lägg filen på servern (t.ex. /sisyfos/feedback.php) och peka FEEDBACK_URL
 * i Tidfull dit. Kräver att PHP:s mail() fungerar hos webbhotellet.
 *
 * 0.20.4: mottagare och avsändare kan stå i feedback-config.php i samma mapp (som i de andra
 * apparna på VPS:en, där filen läggs dit för hand och aldrig skrivs över av publiceringen):
 *   <?php return ['to' => 'kontakt@agrellarkitektur.se', 'from' => 'noreply@agrellarkitektur.se'];
 * Saknas filen gäller konstanterna nedan (webbhotellet). Öppna feedback.php i webbläsaren för att se
 * vilken som används.
 *
 * 0.7.0: kuvertavsändaren (-f) sätts till en adress på den egna domänen och brevet får ett
 * eget Message-ID och Date. Utan dem stoppar Gmail ofta brev som vidarebefordras från
 * webbhotellets brevlåda (SPF/DMARC stämmer inte, eller Message-ID saknas).
 */

// Reserv när feedback-config.php saknas
const TO_STD    = 'ca@agrellarkitektur.se';
const FROM_STD  = 'noreply@agrellarkitektur.se';   // kuvertavsändare (Return-Path) – måste ligga på domänen
const MAX_HOUR  = 30;          // högst så många mejl per timme totalt
const MAX_BYTES = 20000;       // största tillåtna begäran
const KINDS     = ['Fel', 'Förslag', 'Fråga', 'Övrigt'];

// Tillåtna ursprung. '*' går bra eftersom skriptet bara tar emot – det lämnar inte ut något.
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
header('Access-Control-Max-Age: 86400');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');

function svar(int $status, array $data): void {
  http_response_code($status);
  echo json_encode($data, JSON_UNESCAPED_UNICODE);
  exit;
}
// Mottagare och avsändare: feedback-config.php om den finns och är giltig, annars konstanterna
function konfig(): array {
  $f = __DIR__ . '/feedback-config.php';
  $c = is_file($f) ? @include $f : null;
  $ok = is_array($c) && filter_var($c['to'] ?? '', FILTER_VALIDATE_EMAIL) && filter_var($c['from'] ?? '', FILTER_VALIDATE_EMAIL);
  return $ok ? ['to' => $c['to'], 'from' => $c['from'], 'var' => 'feedback-config.php']
             : ['to' => TO_STD, 'from' => FROM_STD, 'var' => is_file($f) ? 'standard (feedback-config.php är ogiltig)' : 'standard'];
}
function ren(string $s, int $max, bool $rader = false): string {
  $s = str_replace("\0", '', $s);
  $s = $rader ? preg_replace("/\r\n?/", "\n", $s) : preg_replace('/[\r\n\t]+/', ' ', $s);
  $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s) ?? '';
  return mb_substr(trim($s), 0, $max, 'UTF-8');
}

// Räknarens fil, öppnad och låst (0.21.2): i datamappen som står i api-config.php, annars i serverns mapp för tillfälliga filer
function rakna() {
  $c = __DIR__ . '/api-config.php'; $c = is_file($c) ? @include $c : null;
  $data = is_array($c) ? rtrim(trim((string)($c['data'] ?? '')), '/') : '';
  foreach (array_filter([$data, sys_get_temp_dir()]) as $dir) {
    if ($dir === $data && !@is_dir($dir)) continue;
    $fp = @fopen($dir . '/sisyfos-feedback-rate.json', 'c+');
    if ($fp && flock($fp, LOCK_EX)) return $fp;
  }
  return null;
}

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
// Kontroll: öppna feedback.php i webbläsaren (0.20.4). Visar bara varifrån inställningen kommer, inga adresser.
if ($_SERVER['REQUEST_METHOD'] === 'GET') svar(200, ['ok' => true, 'config' => konfig()['var'], 'mail' => function_exists('mail') ? 'finns' : 'saknas', 'rate' => rakna() ? 'ok' : 'går inte att skriva – inget skickas']);
$K = konfig();
$TO = $K['to']; $ENVELOPE = $K['from'];
$DOMAIN = substr(strrchr($ENVELOPE, '@'), 1);
$FROM = 'Tidfull synpunkter <' . $ENVELOPE . '>';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') svar(405, ['ok' => false, 'error' => 'Endast POST.']);

$raw = file_get_contents('php://input', false, null, 0, MAX_BYTES + 1);
if ($raw === false || strlen($raw) > MAX_BYTES) svar(413, ['ok' => false, 'error' => 'Meddelandet är för stort.']);
$in = json_decode($raw, true);
if (!is_array($in)) svar(400, ['ok' => false, 'error' => 'Felaktigt format.']);

// Robotfällor: dolt fält som ska vara tomt, och ett formulär som skickas på under tre sekunder.
// Svara "ok" så att roboten inte lär sig något – men skicka inget.
if (!empty($in['hp']) || (isset($in['ms']) && (int)$in['ms'] < 3000)) svar(200, ['ok' => true]);

$kind    = in_array($in['kind'] ?? '', KINDS, true) ? $in['kind'] : 'Övrigt';
$subject = ren((string)($in['subject'] ?? ''), 120);
$message = ren((string)($in['message'] ?? ''), 5000, true);
$reply   = ren((string)($in['reply'] ?? ''), 200);
if ($message === '') svar(400, ['ok' => false, 'error' => 'Synpunkten är tom.']);
if ($reply !== '' && !filter_var($reply, FILTER_VALIDATE_EMAIL)) svar(400, ['ok' => false, 'error' => 'E-postadressen ser inte rätt ut.']);

$info = '';
if (is_array($in['info'] ?? null)) {
  $v = ren((string)($in['info']['version'] ?? ''), 20);
  $f = ren((string)($in['info']['format'] ?? ''), 10);
  $sc = ren((string)($in['info']['screen'] ?? ''), 20);
  $info = "Tidfull $v (format $f), skärm $sc";
}

// Gemensam räknare utan något om avsändaren. Går den inte att läsa och skriva skickas inget (0.21.2) – annars
// skulle spärren mot massutskick falla bort utan att någon märkte det.
$fp = rakna();
if (!$fp) svar(503, ['ok' => false, 'error' => 'Servern kan inte ta emot synpunkter just nu – skicka e-post i stället.']);
$tider = json_decode(stream_get_contents($fp) ?: '[]', true) ?: [];
$tider = array_values(array_filter($tider, fn($t) => $t > time() - 3600));
if (count($tider) >= MAX_HOUR) { flock($fp, LOCK_UN); fclose($fp); svar(429, ['ok' => false, 'error' => 'Många synpunkter just nu – försök igen om en stund.']); }
$tider[] = time(); $ny = json_encode($tider);
// Skriv över från början och korta sedan filen: är disken full blir det fel här, innan något skickas
rewind($fp); $skrivet = @fwrite($fp, $ny); $klar = $skrivet === strlen($ny) && fflush($fp) && ftruncate($fp, strlen($ny));
flock($fp, LOCK_UN); fclose($fp);
if (!$klar) svar(503, ['ok' => false, 'error' => 'Servern kan inte ta emot synpunkter just nu – skicka e-post i stället.']);

$amne = 'Tidfull – ' . $kind . ($subject !== '' ? ': ' . $subject : '');
$text = $message . "\n\n—\n"
      . ($reply !== '' ? "Svar till: $reply\n" : "Anonym (ingen e-postadress angiven)\n")
      . ($info !== '' ? "$info\n" : '')
      . "Skickat " . date('Y-m-d H:i') . " via Tidfull synpunktsformulär.\n";

$huvud = [
  'From: ' . $FROM,
  'Sender: ' . $ENVELOPE,
  'Date: ' . date('r'),
  'Message-ID: <' . bin2hex(random_bytes(12)) . '.sisyfos@' . $DOMAIN . '>',
  'MIME-Version: 1.0',
  'Content-Type: text/plain; charset=UTF-8',
  'Content-Transfer-Encoding: 8bit',
  'X-Mailer: Tidfull',
];
if ($reply !== '') $huvud[] = 'Reply-To: ' . $reply;

mb_internal_encoding('UTF-8');
// Femte argumentet sätter kuvertavsändaren. Vissa webbhotell tillåter det inte – prova då utan.
$ok = @mail($TO, mb_encode_mimeheader($amne, 'UTF-8', 'B'), $text, implode("\r\n", $huvud), '-f' . $ENVELOPE);
if (!$ok) $ok = mail($TO, mb_encode_mimeheader($amne, 'UTF-8', 'B'), $text, implode("\r\n", $huvud));
if (!$ok) svar(500, ['ok' => false, 'error' => 'Servern kunde inte skicka e-post.']);
svar(200, ['ok' => true]);
