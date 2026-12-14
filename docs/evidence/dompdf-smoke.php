<?php
require __DIR__ . '/../../backend/vendor/autoload.php';
if (!class_exists(\Dompdf\Dompdf::class)) { fwrite(STDERR, "Dompdf class missing\n"); exit(1); }
$d = new \Dompdf\Dompdf();
$d->loadHtml('<html><head><style>body{font-family:Arial,sans-serif;color:#30221d}h1{color:#654638}table{width:100%;border-collapse:collapse}th,td{border:1px solid #b9aa9d;padding:9px;text-align:left}.total{text-align:right;font-weight:bold}</style></head><body><h1>GOLDEN CRUMB</h1><p>Sample PDF integration check - TEST DATA ONLY</p><hr><h2>Invoice GC-TEST-001</h2><p>Customer: Presentation Test<br>Order: TEST-001 - Cash on Delivery</p><table><tr><th>Item</th><th>Qty</th><th>Unit price</th><th>Total</th></tr><tr><td>Butter Croissants</td><td>2</td><td>Rs. 780.00</td><td>Rs. 1,560.00</td></tr><tr><td>Subtotal</td><td></td><td></td><td>Rs. 1,560.00</td></tr></table><p class="total">TOTAL: Rs. 1,910.00 (sample delivery included)</p><small>Synthetic invoice for OTS integration evidence. No customer data.</small></body></html>');
$d->setPaper('A4'); $d->render();
$bytes = $d->output();
if (substr($bytes, 0, 5) !== '%PDF-') { fwrite(STDERR, "Invalid PDF signature\n"); exit(2); }
file_put_contents(__DIR__ . '/dompdf-smoke.pdf', $bytes);
echo 'DOMPDF_CLASS=available'.PHP_EOL.'PDF_SIGNATURE='.substr($bytes,0,5).PHP_EOL.'PDF_BYTES='.strlen($bytes).PHP_EOL.'RESULT=PASS'.PHP_EOL;
