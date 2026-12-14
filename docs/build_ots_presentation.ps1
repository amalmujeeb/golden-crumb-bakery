$ErrorActionPreference = 'Stop'
trap { if($pres){$pres.Close()}; if($ppt){$ppt.Quit()}; throw $_ }
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$ev = Join-Path $PSScriptRoot 'evidence'
$out = Join-Path $PSScriptRoot 'Golden_Crumb_OTS_Group_Presentation_FINAL_20261214_v4.pptx'

function Rgb([int]$r,[int]$g,[int]$b) { return [int]($r + 256*$g + 65536*$b) }
$Cocoa = Rgb 48 34 29; $Brown = Rgb 101 70 56; $Gold = Rgb 198 163 106
$Cream = Rgb 247 243 237; $White = Rgb 255 255 255; $Muted = Rgb 118 105 94
$Green = Rgb 65 119 79; $Red = Rgb 154 76 61

$ppt = New-Object -ComObject PowerPoint.Application
$ppt.Visible = -1
$ppt.WindowState = 2
$pres = $ppt.Presentations.Add()
$pres.PageSetup.SlideWidth = 960
$pres.PageSetup.SlideHeight = 540
$script:slideNo = 0

function New-Slide([string]$eyebrow,[string]$title,[string]$speaker) {
    $script:slideNo++
    $s = $pres.Slides.Add($script:slideNo,12)
    $s.FollowMasterBackground = 0
    $s.Background.Fill.ForeColor.RGB = $Cream
    $bar = $s.Shapes.AddShape(1,0,0,960,8); $bar.Fill.ForeColor.RGB=$Gold; $bar.Line.Visible=0
    Add-Text $s 42 22 850 20 $eyebrow.ToUpper() 11 $Brown $true | Out-Null
    Add-Text $s 42 48 880 42 $title 27 $Cocoa $true | Out-Null
    Add-Text $s 42 510 740 18 $speaker 10 $Muted $false | Out-Null
    Add-Text $s 900 508 30 18 ("{0:D2}" -f $script:slideNo) 10 $Brown $true 'right' | Out-Null
    return $s
}
function Add-Text($s,[double]$x,[double]$y,[double]$w,[double]$h,[string]$text,[double]$size,[int]$color,[bool]$bold=$false,[string]$align='left') {
    $sh = $s.Shapes.AddTextbox(1,$x,$y,$w,$h)
    $sh.Fill.Visible=0; $sh.Line.Visible=0
    $tf=$sh.TextFrame; $tf.WordWrap=-1; $tf.AutoSize=0
    $tf.MarginLeft=2; $tf.MarginRight=2; $tf.MarginTop=2; $tf.MarginBottom=2
    $text=$text.Replace('\n',[string][char]13)
    $tr=$tf.TextRange; $tr.Text=$text
    $tr.Font.Name='Aptos'; $tr.Font.Size=$size; $tr.Font.Color.RGB=$color; $tr.Font.Bold=[int]$bold
    $tr.ParagraphFormat.SpaceAfter=5
    if($align -eq 'center'){$tr.ParagraphFormat.Alignment=2}elseif($align -eq 'right'){$tr.ParagraphFormat.Alignment=3}else{$tr.ParagraphFormat.Alignment=1}
}
function Add-Card($s,[double]$x,[double]$y,[double]$w,[double]$h,[string]$heading,[string]$body,[double]$bodySize=15) {
    $box=$s.Shapes.AddShape(5,$x,$y,$w,$h); $box.Fill.ForeColor.RGB=$White; $box.Line.ForeColor.RGB=(Rgb 231 222 211); $box.Line.Weight=1
    Add-Text $s ($x+16) ($y+13) ($w-32) 24 $heading 16 $Brown $true
    Add-Text $s ($x+16) ($y+43) ($w-32) ($h-52) $body $bodySize $Cocoa $false
}
function Add-Pic($s,[string]$file,[double]$x,[double]$y,[double]$w,[double]$h,[string]$caption='') {
    $path=Join-Path $ev $file
    if(Test-Path $path){
      $pic=$s.Shapes.AddPicture($path,0,-1,$x,$y,$w,$h)
      $frame=$s.Shapes.AddShape(1,$x,$y,$w,$h); $frame.Fill.Visible=0; $frame.Line.ForeColor.RGB=(Rgb 221 211 200); $frame.Line.Weight=1; $frame.ZOrder(1)
      if($caption){Add-Text $s $x ($y+$h+5) $w 18 $caption 10 $Muted $false 'center'}
    }
}
function Add-Pill($s,[double]$x,[double]$y,[double]$w,[string]$text,[int]$fill=$Brown,[int]$fore=$White){
  $p=$s.Shapes.AddShape(5,$x,$y,$w,28);$p.Fill.ForeColor.RGB=$fill;$p.Line.Visible=0
  Add-Text $s ($x+4) ($y+4) ($w-8) 19 $text 11 $fore $true 'center'
}

# Member 1 — system introduction + Bootstrap
$s=New-Slide 'Group presentation · Golden Crumb' 'A smarter bakery, from browsing to billing' 'MEMBER 1 · SYSTEM INTRODUCTION'
Add-Text $s 44 112 400 100 'Golden Crumb\nOnline Bakery Management System' 30 $Cocoa $true
Add-Text $s 46 225 370 58 'A customer storefront and admin workspace connected to a PHP API and MySQL database.' 17 $Muted $false
Add-Pic $s 'storefront-desktop.png' 470 105 445 292 'Live storefront screenshot · local system'
Add-Card $s 44 330 122 125 'FRONTEND' 'React routes; customer and admin screens.' 13
Add-Card $s 177 330 122 125 'SERVICE' 'PHP API; auth, orders and business rules.' 13
Add-Card $s 310 330 122 125 'DATA' 'MySQL stores products, users and invoices.' 13
Add-Pill $s 472 426 122 'Bootstrap'
Add-Pill $s 604 426 95 'Swiper'
Add-Pill $s 709 426 132 'SweetAlert2'
Add-Pill $s 851 426 84 'Dompdf'
Add-Text $s 470 465 445 28 'Four OTS libraries support presentation, browsing, feedback and PDF output.' 14 $Brown $false

$s=New-Slide 'Member 1 · OTS component 1' 'Bootstrap | responsive layout and controls' 'MEMBER 1 · BOOTSTRAP'
Add-Text $s 48 110 430 38 'What it is' 19 $Brown $true
Add-Text $s 48 144 420 54 'An open-source CSS/JavaScript framework for responsive grids, forms, buttons and tables.' 16 $Cocoa
Add-Text $s 48 210 420 25 'WHERE / HOW THIS SYSTEM USES IT' 12 $Brown $true
Add-Text $s 48 239 420 84 '• main.jsx imports Bootstrap CSS and bundle\n• App.jsx and Admin.jsx use container/grid, buttons, form controls and responsive tables\n• readability.css raises small UI text sizes' 15 $Cocoa
Add-Text $s 48 333 420 24 'ADVANTAGES' 12 $Green $true
Add-Text $s 48 356 420 52 'Faster responsive UI; consistent familiar controls; less repeated layout CSS.' 15 $Cocoa
Add-Text $s 48 413 420 24 'LIMITS + WIDER USE' 12 $Red $true
Add-Text $s 48 435 420 54 'Custom CSS may conflict; check mobile and keyboard use. Common in commerce, dashboards, education and SaaS sites.' 14 $Cocoa
Add-Pic $s 'storefront-mobile.png' 535 108 185 386 'Mobile layout after readability update'
Add-Text $s 746 120 180 30 'Integration point' 15 $Brown $true
Add-Text $s 746 152 180 88 'frontend/src/main.jsx\nfrontend/src/App.jsx\nfrontend/src/Admin.jsx\nfrontend/src/readability.css' 13 $Cocoa
Add-Pill $s 746 256 170 'MOBILE CHECK · PASS' $Green
Add-Text $s 746 292 180 80 '402px viewport; document width also 402px. Screenshot: docs/evidence/storefront-mobile.png' 13 $Muted
Add-Text $s 746 385 180 78 'Official docs: getbootstrap.com/docs/5.3/\nUse examples: commerce, dashboards, education and SaaS.' 12 $Muted

# Member 2 — Swiper
$s=New-Slide 'Member 2 · OTS component 2' 'Swiper | product discovery carousel' 'MEMBER 2 · SWIPER'
Add-Text $s 48 112 365 25 'INTRODUCTION + SYSTEM ROLE' 12 $Brown $true
Add-Text $s 48 142 380 78 'Swiper is a touch-enabled slider library. Here, the React catalogue places bakery products in swipeable slides.' 17 $Cocoa
Add-Text $s 48 232 380 24 'INTEGRATION' 12 $Brown $true
Add-Text $s 48 258 380 74 'App.jsx imports Swiper, SwiperSlide, Autoplay, Navigation and Pagination. Product API data becomes slides; breakpoints adjust how many are visible.' 15 $Cocoa
Add-Text $s 48 344 380 22 'ADVANTAGES' 12 $Green $true
Add-Text $s 48 368 380 50 'Touch-friendly browsing; built-in arrows/dots; responsive slide counts.' 15 $Cocoa
Add-Text $s 48 424 380 22 'WIDER USE' 12 $Brown $true
Add-Text $s 48 447 380 42 'Common patterns: product galleries, media stories, portfolios and onboarding.' 14 $Cocoa
Add-Pic $s 'swiper-products.png' 450 115 470 310 '17 bakery products loaded into the live carousel'
Add-Pill $s 532 450 150 '17 SLIDES · PASS' $Green
Add-Text $s 450 485 470 20 'Docs: swiperjs.com/demos · Evidence: browser-integration-result.txt' 11 $Muted $false 'center'

$s=New-Slide 'Member 2 · integration tests' 'Swiper | advantages, risks and test evidence' 'MEMBER 2 · SWIPER'
Add-Card $s 45 112 278 130 'ADVANTAGES' 'Touch navigation and responsive breakpoints reduce custom slider code.' 15
Add-Card $s 340 112 278 130 'RISKS / LIMITS' 'Autoplay can distract; large images affect performance; keyboard and screen-reader behavior needs checks.' 14
Add-Card $s 635 112 278 130 'MITIGATION' 'Optimize images, keep visible controls, test keyboard/touch and consider reduced motion.' 14
Add-Text $s 50 270 420 25 'TEST CASES · OBSERVED RESULTS' 13 $Brown $true
Add-Text $s 50 303 440 140 'SW-02  Catalogue rendered 17 product slides — PASS\nSW-03  Autoplay advanced active slide 1 → 2 — PASS\nSW-04  Next control changed active slide 0 → 1 — PASS\nSW-05  Physical touch swipe — manual device check pending' 15 $Cocoa
Add-Pic $s 'swiper-products.png' 550 273 340 190 'System screenshot used as component test evidence'

# Member 3 — SweetAlert2
$s=New-Slide 'Member 3 · OTS component 3' 'SweetAlert2 | clear feedback and confirmation' 'MEMBER 3 · SWEETALERT2'
Add-Text $s 48 112 390 24 'INTRODUCTION + SYSTEM ROLE' 12 $Brown $true
Add-Text $s 48 142 390 70 'A customizable popup library used for login/signup, checkout details, confirmations and success/error messages.' 17 $Cocoa
Add-Text $s 48 225 390 24 'HOW THE WRAPPER WORKS' 12 $Brown $true
Add-Text $s 48 252 390 100 'User action → Swal.fire() opens a dialog → user confirms/cancels → code checks isConfirmed → API request runs → result message appears.' 15 $Cocoa
Add-Text $s 48 364 390 22 'ADVANTAGES + WIDER USE' 12 $Green $true
Add-Text $s 48 388 390 56 'Consistent branded dialogs; useful for account forms, checkout feedback and destructive-action prompts.' 14 $Cocoa
Add-Text $s 48 450 390 22 'RISK' 12 $Red $true
Add-Text $s 48 472 390 32 'Escape dynamic HTML; handle async errors and keyboard focus.' 13 $Cocoa
Add-Pic $s 'sweetalert-login.png' 630 105 190 380 'Live sign-in dialog · test evidence'
Add-Text $s 500 168 120 94 'Sign-in, sign-up, checkout, order confirmations and admin forms call Swal.fire().' 13 $Cocoa
Add-Text $s 500 285 120 95 'Code: App.jsx / Admin.jsx. Official docs: sweetalert2.github.io' 12 $Muted

$s=New-Slide 'Member 3 · integration tests' 'SweetAlert2 | test evidence and realistic risks' 'MEMBER 3 · SWEETALERT2'
Add-Card $s 48 112 275 106 'ACCESSIBILITY' 'Test focus order, labels, Escape/cancel and keyboard access.' 14
Add-Card $s 340 112 275 106 'SECURITY' 'Never place unescaped user text into raw HTML dialog content.' 14
Add-Card $s 632 112 275 106 'RELIABILITY' 'Catch API failures; prevent duplicate submissions; preserve user input.' 14
Add-Text $s 52 253 430 26 'TEST CASES · OBSERVED RESULTS' 13 $Brown $true
Add-Text $s 52 286 430 165 'SA-02  Sign-in dialog and fields shown — PASS\nSA-03  Cancel branch blocks action — PASS (source check)\nSA-04  Invalid login shows service error dialog — PASS\nSA-05  Admin product edit dialog — authenticated manual check pending' 15 $Cocoa
Add-Pic $s 'sweetalert-invalid-login.png' 745 226 130 260 'System screenshot · error feedback'
Add-Text $s 520 270 205 130 'The screenshot shows the real system rejecting deliberately invalid test credentials. No account or order data was changed.' 15 $Cocoa

# Member 4 — Dompdf
$s=New-Slide 'Member 4 · OTS component 4' 'Dompdf | invoice PDF generation on the server' 'MEMBER 4 · DOMPDF'
Add-Text $s 48 112 425 24 'INTRODUCTION + SYSTEM ROLE' 12 $Brown $true
Add-Text $s 48 142 425 70 'Dompdf converts server-built HTML into a downloadable PDF. It is a PHP backend package, not a browser UI component.' 17 $Cocoa
Add-Text $s 48 222 425 24 'IN THIS SYSTEM' 12 $Brown $true
Add-Text $s 48 249 425 122 'GET /api/invoices/{id} → authorization check → MySQL order/customer/items → escape values → HTML invoice → Dompdf A4 render → application/pdf download.' 15 $Cocoa
Add-Text $s 48 379 425 22 'ADVANTAGES' 12 $Green $true
Add-Text $s 48 402 425 54 'Reuses HTML templates; generates invoices inside the PHP app; easy download flow.' 14 $Cocoa
Add-Text $s 48 461 425 22 'LIMITS + OTHER USES' 12 $Red $true
Add-Text $s 48 484 425 24 'CSS subset/page breaks; memory cost. Used for receipts, statements and reports.' 13 $Cocoa
Add-Card $s 520 125 382 228 'FRONTEND TEST FLOW' 'Customer opens My Orders → selects Download Invoice → PHP checks session and ownership → Dompdf renders saved invoice HTML → browser downloads PDF.\n\nThe workbook records UI steps and screenshot evidence.\nOfficial docs: dompdf.net/documentation' 15
Add-Card $s 520 373 382 112 'CURRENT EVIDENCE' 'Signed-out My Orders gate: PASS. Real invoice download and PDF-to-order comparison: pending an existing demo order. Synthetic smoke PDF is supporting evidence only.' 14

$s=New-Slide 'Member 4 · system integration' 'How the four OTS components work together' 'MEMBER 4 · FINAL MODULE INTERACTION DIAGRAM'
Add-Text $s 42 102 876 27 'MAIN REQUEST FLOW' 13 $Brown $true 'center'
$bx=@(42,270,498,726);$bw=192;$by=140;$bh=84
$labels=@(
  "CUSTOMER / ADMIN`nBrowser action",
  "REACT UI`nBootstrap + Swiper`nSweetAlert2 dialogs",
  "PHP REST API`nAuth + validation`nOrder / invoice wrapper",
  "MYSQL`nProducts · users`nOrders · invoices"
)
for($i=0;$i -lt 4;$i++){
  $box=$s.Shapes.AddShape(5,$bx[$i],$by,$bw,$bh);$box.Fill.ForeColor.RGB=($(if($i -eq 1){Rgb 239 226 204}else{$White}));$box.Line.ForeColor.RGB=$Brown;$box.Line.Weight=1.25
  Add-Text $s ($bx[$i]+7) ($by+12) ($bw-14) ($bh-22) $labels[$i] 14 $Cocoa ($i -eq 1) 'center'
  if($i -lt 3){Add-Text $s ($bx[$i]+$bw) ($by+25) 34 30 '→' 23 $Brown $true 'center'}
}
Add-Text $s 45 244 872 26 'INVOICE PATH' 13 $Brown $true 'center'
Add-Card $s 72 278 228 82 '1 · Request' 'Authorized customer/admin requests invoice.' 14
Add-Card $s 365 278 228 82 '2 · Dompdf' 'PHP turns invoice HTML into an A4 PDF.' 14
Add-Card $s 658 278 228 82 '3 · Download' 'PDF response is downloaded in the browser.' 14
Add-Text $s 300 306 65 27 '→' 23 $Brown $true 'center'; Add-Text $s 593 306 65 27 '→' 23 $Brown $true 'center'
Add-Text $s 48 382 865 23 'INTEGRATION CHECK SNAPSHOT' 12 $Brown $true
Add-Text $s 48 411 865 72 'UI SCREENSHOTS  Bootstrap layout/filter · Swiper product cards · SweetAlert login/signup/error/remove · signed-out order gate\nPENDING  Manual touch swipe · real order invoice download and comparison (requires a demo order)' 14 $Cocoa
Add-Text $s 48 482 865 18 'No public, audited global usage count is published for all four libraries; wider-use examples are descriptive, not invented statistics.' 10 $Muted

$pres.SaveAs($out,24)
$previewDir=Join-Path $env:TEMP 'golden-crumb-ppt-preview-20261214'
New-Item -ItemType Directory -Path $previewDir -Force | Out-Null
$pres.Export($previewDir,'PNG',1280,720)
$pres.Close(); $ppt.Quit()
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
Write-Output "Created $out"
