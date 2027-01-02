<?php
/* Sends the forms of this website to one mailbox. Made by MASH App and Website Builder.
   Only forms and fields that the plan knows are accepted. Needs PHP 7.4 or newer with mail(). */
declare(strict_types=1);
const TO = __TO__;
const FROM = __FROM__;
const SITE = __SITE__;
const FORMS = __FORMS__;
const PER_HOUR = 8;

$json = strpos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') === 0;
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

function answer(int $code, string $text): void {
    global $json;
    http_response_code($code);
    header('Content-Type: ' . ($json ? 'application/json' : 'text/plain') . '; charset=utf-8');
    echo $json ? json_encode(['ok' => $code < 300, 'text' => $text]) : $text;
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') answer(405, 'Only POST');
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && parse_url($origin, PHP_URL_HOST) !== preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? '')) answer(403, 'Wrong website');
$data = $json ? json_decode((string) file_get_contents('php://input', false, null, 0, 60000), true) : $_POST;
if (!is_array($data)) answer(400, 'Nothing to read');
if (!empty($data['website_url'])) answer(200, 'Thank you');           // filled in by robots only
$name = is_string($data['form'] ?? null) ? $data['form'] : '';
if (!isset(FORMS[$name])) answer(400, 'Unknown form');

$lines = [];
$reply = '';
foreach (FORMS[$name] as $field => [$label, $type, $required]) {
    $v = $data[$field] ?? '';
    $v = is_scalar($v) ? trim(str_replace("\0", '', (string) $v)) : '';
    if ($type !== 'long') $v = (string) preg_replace('/[\r\n]+/', ' ', $v);
    if ($required && $v === '') answer(422, "$label is missing");
    if (strlen($v) > ($type === 'long' ? 20000 : 1000)) answer(422, "$label is too long");
    if ($type === 'email' && $v !== '') {
        if (!filter_var($v, FILTER_VALIDATE_EMAIL)) answer(422, "$label is not an email address");
        $reply = $v;
    }
    $lines[] = "$label: $v";
}

// at most PER_HOUR messages from one address; the address itself is not stored
$log = sys_get_temp_dir() . '/form-' . hash('sha256', __FILE__ . '|' . ($_SERVER['REMOTE_ADDR'] ?? ''));
$f = @fopen($log, 'c+');
if ($f && flock($f, LOCK_EX)) {
    $recent = array_filter(explode("\n", (string) stream_get_contents($f)), fn($t) => (int) $t > time() - 3600);
    if (count($recent) >= PER_HOUR) answer(429, 'Too many messages. Please try later.');
    $recent[] = (string) time();
    ftruncate($f, 0); rewind($f); fwrite($f, implode("\n", $recent)); fclose($f);
}

$head = ['From' => FROM, 'Content-Type' => 'text/plain; charset=utf-8', 'MIME-Version' => '1.0'];
if ($reply !== '') $head['Reply-To'] = $reply;
$subject = '=?UTF-8?B?' . base64_encode(SITE . ': ' . $name) . '?=';
if (!mail(TO, $subject, implode("\n\n", $lines), $head)) answer(500, 'The mail could not be sent');
answer(200, 'Thank you');
