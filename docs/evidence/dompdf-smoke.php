<?php
require __DIR__ . '/../../backend/vendor/autoload.php';
if (!class_exists(\Dompdf\Dompdf::class)) { fwrite(STDERR, "Dompdf class missing\n"); exit(1); }
$d = new \Dompdf\Dompdf();
$d->loadHtml('<h1>Golden Crumb integration smoke test</h1><p>Invoice PDF render check.</p>');
$d->setPaper('A4'); $d->render();
$bytes = $d->output();
if (substr($bytes, 0, 5) !== '%PDF-') { fwrite(STDERR, "Invalid PDF signature\n"); exit(2); }
file_put_contents(__DIR__ . '/dompdf-smoke.pdf', $bytes);
echo 'DOMPDF_CLASS=available'.PHP_EOL.'PDF_SIGNATURE='.substr($bytes,0,5).PHP_EOL.'PDF_BYTES='.strlen($bytes).PHP_EOL.'RESULT=PASS'.PHP_EOL;
