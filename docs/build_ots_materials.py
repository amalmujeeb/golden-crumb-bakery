from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
EVID = DOCS / 'evidence'
EVID.mkdir(parents=True, exist_ok=True)

# Reproducible Dompdf integration smoke evidence. This deliberately renders a
# test invoice in memory and writes only the evidence PDF, never application data.
php = r'''<?php
require __DIR__ . '/../../backend/vendor/autoload.php';
if (!class_exists(\Dompdf\Dompdf::class)) { fwrite(STDERR, "Dompdf class missing\n"); exit(1); }
$d = new \Dompdf\Dompdf();
$d->loadHtml('<html><head><style>body{font-family:Arial,sans-serif;color:#30221d}h1{color:#654638}table{width:100%;border-collapse:collapse}th,td{border:1px solid #b9aa9d;padding:9px;text-align:left}.total{text-align:right;font-weight:bold}</style></head><body><h1>GOLDEN CRUMB</h1><p>Sample PDF integration check - TEST DATA ONLY</p><hr><h2>Invoice GC-TEST-001</h2><p>Customer: Presentation Test<br>Order: TEST-001 - Cash on Delivery</p><table><tr><th>Item</th><th>Qty</th><th>Unit price</th><th>Total</th></tr><tr><td>Butter Croissants</td><td>2</td><td>Rs. 780.00</td><td>Rs. 1,560.00</td></tr><tr><td>Subtotal</td><td></td><td></td><td>Rs. 1,560.00</td></tr></table><p class="total">TOTAL: Rs. 1,910.00 (sample delivery included)</p><small>Synthetic invoice for OTS integration evidence. No customer data.</small></body></html>');
$d->setPaper('A4'); $d->render();
$bytes = $d->output();
if (substr($bytes, 0, 5) !== '%PDF-') { fwrite(STDERR, "Invalid PDF signature\n"); exit(2); }
file_put_contents(__DIR__ . '/dompdf-smoke.pdf', $bytes);
echo 'DOMPDF_CLASS=available'.PHP_EOL.'PDF_SIGNATURE='.substr($bytes,0,5).PHP_EOL.'PDF_BYTES='.strlen($bytes).PHP_EOL.'RESULT=PASS'.PHP_EOL;
'''
(EVID / 'dompdf-smoke.php').write_text(php, encoding='utf-8')
dompdf_log_path = EVID / 'dompdf-smoke-result.txt'
dompdf_log = dompdf_log_path.read_text(encoding='utf-8-sig') if dompdf_log_path.exists() else 'NOT RUN: execute docs/evidence/dompdf-smoke.php with PHP CLI and record its output.\n'

summary = '''Verification snapshot: 14 December 2026 (local workspace)
Frontend production build: PASS (Vite transformed 143 modules and emitted dist assets).
Frontend dev URL response: HTTP 200 at http://localhost:5176/.
Products API response: HTTP 200 at http://localhost:8000/api/products.
Browser interactive/visual checks: NOT RUN by this artifact generator; the workbook marks them explicitly.
'''
(EVID / 'workspace-smoke-result.txt').write_text(summary, encoding='utf-8')

tests = {
 'Bootstrap': [
  ('BS-01','Storefront desktop display','Open http://localhost:5176/ in a desktop browser.','Header, hero, category controls and product section are visible without a blank page.','PASS: desktop storefront rendered and screenshot captured.','PASS — frontend','docs/evidence/storefront-desktop.png'),
  ('BS-02','Mobile responsive layout','Set browser to 402px wide and open the storefront. Check right edge and hero text.','Page has no horizontal overflow; hero text and controls fit.','PASS: viewport and document width both measured 402px; hero heading fits.','PASS — frontend','docs/evidence/storefront-mobile.png; docs/evidence/browser-integration-result.txt'),
  ('BS-03','Mobile navigation toggle','At mobile width, tap the hamburger menu button once, then again.','First tap opens navigation; second tap closes it.','PASS: menu opened with aria-expanded=true and links visible; screenshot captured.','PASS — frontend','docs/evidence/bootstrap-nav-mobile.png; docs/evidence/browser-integration-result.txt'),
  ('BS-04','Small viewport visual layout','Open storefront at a narrow mobile viewport and inspect overflow, readability and controls.','No horizontal overflow; controls remain usable at mobile width.','PASS: at 402px viewport, document width measured 402px; hero text fits. Mobile screenshot captured.','PASS — browser','docs/evidence/storefront-mobile.png; docs/evidence/browser-integration-result.txt'),
  ('BS-05','Category filter control','On the storefront, tap the Bread category chip.','Bread chip becomes selected and carousel shows matching bread products only.','PASS: Bread selected and 2 matching slides shown; screenshot captured.','PASS — frontend','docs/evidence/bootstrap-category-filter.png; docs/evidence/browser-integration-result.txt'),
 ],
 'Swiper': [
  ('SW-01','Product cards displayed','Open storefront and scroll to the featured product carousel.','Product cards appear with images, names and prices.','PASS: 17 product slides rendered and screenshot captured.','PASS — frontend','docs/evidence/swiper-products.png; docs/evidence/browser-integration-result.txt'),
  ('SW-02','Next arrow navigation','Click the carousel next arrow once.','The next product becomes active.','PASS: active slide changed from index 0 to 1.','PASS — frontend','docs/evidence/swiper-products.png; docs/evidence/browser-integration-result.txt'),
  ('SW-03','Automatic slide movement','Leave the carousel idle for about five seconds.','Carousel advances automatically to another product.','PASS: autoplay was running and active index advanced from 1 to 2.','PASS — frontend','docs/evidence/swiper-products.png; docs/evidence/browser-integration-result.txt'),
  ('SW-04','Pagination navigation','Click a visible pagination dot under the carousel.','The carousel moves to the product group represented by that dot.','NOT RUN: scripted dot click left active index at 0; verify manually and capture the changed slide.','NOT RUN — manual frontend check','Capture screenshot: docs/evidence/swiper-pagination.png'),
  ('SW-05','Touch swipe on mobile','On a phone or mobile emulation, swipe horizontally across a product card.','A horizontal swipe changes the active product without breaking the page layout.','NOT RUN: requires a manual touch/swipe gesture.','NOT RUN — manual frontend check','Capture screenshot: docs/evidence/swiper-touch.png'),
 ],
 'SweetAlert2': [
  ('SA-01','Sign-in dialog','On the frontend, click Sign in.','Sign-in dialog shows email/password fields and Sign in/Cancel actions.','PASS: Welcome back dialog and actions displayed.','PASS — frontend','docs/evidence/sweetalert-login.png'),
  ('SA-02','Create-account dialog','Click Create account on the storefront.','Registration dialog and required fields appear.','PASS: Create your account dialog displayed.','PASS — frontend','docs/evidence/sweetalert-signup.png'),
  ('SA-03','Invalid sign-in message','In sign-in dialog enter invalid-user@example.test and an incorrect password; submit.','A clear error appears and user remains signed out.','PASS: API rejected credentials; sign-in error dialog displayed.','PASS — frontend','docs/evidence/sweetalert-invalid-login.png'),
  ('SA-04','Remove item confirmation cancellation','Add any product, open basket, choose Remove, then choose Cancel in confirmation.','Confirmation appears; cancelling leaves the item in basket.','PASS: remove confirmation appeared; after Cancel one basket line remained.','PASS — frontend','docs/evidence/sweetalert-remove-confirm.png; docs/evidence/browser-integration-result.txt'),
  ('SA-05','Signed-out order feedback','While signed out, open My Orders.','Frontend explains sign-in is required and does not show another user’s order data.','PASS: signed-out order gate displayed.','PASS — frontend','docs/evidence/customer-orders-signed-out.png'),
 ],
 'Dompdf': [
  ('DP-01','Open order history while signed out','In the frontend click My Orders without signing in.','A sign-in-required message is shown; private orders are hidden.','PASS: signed-out order gate displayed.','PASS — frontend UI','docs/evidence/customer-orders-signed-out.png'),
  ('DP-02','Sign in and view order history','Sign in as a test customer and open My Orders.','Only that customer’s order rows and invoice actions are displayed.','NOT RUN: requires a prepared demo customer session and existing order.','NOT RUN — frontend manual check','Capture screenshot: docs/evidence/customer-orders.png'),
  ('DP-03','Invoice action availability','On a customer order row, locate and select Download Invoice.','The selected order’s invoice action is visible and initiates the PDF request.','NOT RUN: no authenticated order was used in this evidence run.','NOT RUN — frontend manual check','Capture screenshot: docs/evidence/invoice-button.png'),
  ('DP-04','Download invoice from UI','Click Download Invoice for an existing test order.','Browser downloads a readable A4 PDF for that order.','NOT RUN: needs an existing demo/test order; synthetic smoke PDF is not a UI download.','NOT RUN — frontend manual check','Save screenshot plus downloaded PDF: docs/evidence/invoice-download.png; docs/evidence/invoice-download.pdf'),
  ('DP-05','Compare downloaded invoice with order UI','Compare invoice number, customer, items, quantities and total with the order details on screen.','PDF values match the selected order and no unrelated customer data appears.','NOT RUN: needs authenticated order and downloaded invoice.','NOT RUN — frontend manual check','Capture order and PDF screenshots: docs/evidence/invoice-order-ui.png; docs/evidence/invoice-pdf.png'),
 ]
}
integration_tests = [
 ('INT-01','Catalogue UI integration: Bootstrap + API + Swiper','Start frontend and PHP API; open storefront at mobile width; load catalogue and inspect slide count/overflow.','Responsive storefront loads product data into Swiper without horizontal overflow.','PASS: frontend and products API returned HTTP 200; 17 slides rendered; 402px viewport and document width both measured 402px.','PASS — integrated browser/API','docs/evidence/workspace-smoke-result.txt; docs/evidence/browser-integration-result.txt; docs/evidence/storefront-mobile.png'),
 ('INT-02','Basket UI integration: Bootstrap + Swiper + SweetAlert2','From catalogue select Add on a product; acknowledge feedback; open basket; choose Remove then Cancel.','Product can be added in UI and cancellation leaves it in the basket without completing checkout.','PASS: product was added; removal confirmation appeared and Cancel preserved one basket line.','PASS — frontend interaction','docs/evidence/sweetalert-remove-confirm.png; docs/evidence/browser-integration-result.txt'),
 ('INT-03','Invoice UI integration: order history + Dompdf download','While signed out open My Orders, then repeat after sign-in with an existing demo order and select Download Invoice.','Sign-in gate protects order history; authorized customer can download their own PDF invoice.','Signed-out gate passed; authenticated download was not run because no test order was selected.','PARTIAL — invoice UI pending','docs/evidence/customer-orders-signed-out.png; when available add docs/evidence/invoice-download.png and invoice-download.pdf'),
]
defect_rows = [
 ('D-01','Storefront render crash','Critical','App referenced undefined categories variable when rendering category chips; browser showed blank page / ReferenceError.','Derive category list from loaded products and apply category filter.','Fixed','frontend/src/App.jsx; production build and mobile browser evidence.'),
 ('D-02','Mobile hero horizontal overflow and invisible navbar toggle icon','Major','At narrow width hero heading overflowed and toggle affordance was not visible.','Add mobile heading sizing/width rules and explicit Bootstrap icon styling for the toggle.','Fixed','docs/evidence/storefront-mobile.png; docs/evidence/bootstrap-nav-mobile.png; browser metrics.'),
]

# Small, valid WordprocessingML writer using only Python standard library.
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def run(text, bold=False, color=None, size=None, italic=False):
    props=[]
    if bold: props.append('<w:b/>')
    if italic: props.append('<w:i/>')
    if color: props.append(f'<w:color w:val="{color}"/>')
    if size: props.append(f'<w:sz w:val="{size}"/>')
    rp=f'<w:rPr>{"".join(props)}</w:rPr>' if props else ''
    return f'<w:r>{rp}<w:t xml:space="preserve">{escape(str(text))}</w:t></w:r>'
def para(text='', style=None, bold=False, color=None, size=None, align=None, before=0, after=100, italic=False):
    ppr=[]
    if style: ppr.append(f'<w:pStyle w:val="{style}"/>')
    if align: ppr.append(f'<w:jc w:val="{align}"/>')
    ppr.append(f'<w:spacing w:before="{before}" w:after="{after}"/>')
    return '<w:p><w:pPr>'+''.join(ppr)+'</w:pPr>'+run(text,bold,color,size,italic)+'</w:p>'
def cell(text, fill='FFFFFF', bold=False, color='252525', width=2200, size=19):
    return f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/><w:shd w:fill="{fill}"/><w:vAlign w:val="center"/></w:tcPr>{para(text,bold=bold,color=color,size=size,after=60)}<w:p/></w:tc>'
def table(rows, widths=None, header=True):
    widths=widths or [3000]*len(rows[0])
    grid=''.join(f'<w:gridCol w:w="{x}"/>' for x in widths)
    out=['<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders><w:top w:val="single" w:sz="5" w:color="D8CFC7"/><w:left w:val="single" w:sz="5" w:color="D8CFC7"/><w:bottom w:val="single" w:sz="5" w:color="D8CFC7"/><w:right w:val="single" w:sz="5" w:color="D8CFC7"/><w:insideH w:val="single" w:sz="4" w:color="E6E0DB"/><w:insideV w:val="single" w:sz="4" w:color="E6E0DB"/></w:tblBorders></w:tblPr><w:tblGrid>'+grid+'</w:tblGrid>']
    for ri,row in enumerate(rows):
        out.append('<w:tr>'+''.join(cell(x,'654638' if ri==0 and header else ('F7F3EF' if ri%2 else 'FFFFFF'),ri==0 and header,'FFFFFF' if ri==0 and header else '252525',widths[i],18 if len(rows[0])>3 else 20) for i,x in enumerate(row))+'</w:tr>')
    out.append('</w:tbl>'); return ''.join(out)
def bullet(text): return para('•  '+text,after=70)

body=[]
body.append(para('GOLDEN CRUMB',bold=True,color='8A5A3C',size=22,align='center',after=160))
body.append(para('OTS COMPONENT INTEGRATION',bold=True,color='30221D',size=42,align='center',after=100))
body.append(para('System explanation, component analysis, integration flow and test evidence plan',color='654638',size=24,align='center',after=300))
body.append(para('Group Presentation Document',bold=True,size=26,align='center',after=180))
body.append(para('System: Golden Crumb Online Bakery Management System',align='center',after=80))
body.append(para('Presentation date: 14 December 2026',align='center',after=80))
body.append(para('Group members: ______________________________________________',align='center',after=100))
body.append(para('Prepared from the project source code and local integration checks.',italic=True,color='777777',size=19,align='center',after=300))
body.append(para('Purpose and marking alignment',style='Heading1'))
body.append(para('This document is designed for a group presentation where each member owns one integrated off-the-shelf (OTS) component. It explains the bakery system, why each component was selected, where its wrapper/integration sits, data flow, risks, test cases and evidence status. The final page is the module interaction diagram.'))
body.append(table([['Rubric area','How this document supports it'],['Component choice (10)','Use case, OTS classification, selection rationale and alternatives/risks.'],['Integration and wrapper (15)','Source locations and the integration sequence for each package.'],['Explanation and risks (10)','How the component works in this application and realistic limitations.'],['Tests and evidence (15)','Workbook contains five test cases per component; executed and pending cases are distinguished.'],['Group integration (40)','System overview, combined workflow and final-page module diagram.']], [2700,6500]))
body.append(para('Team presentation split',style='Heading1'))
body.append(table([['Speaker','Component / section','Suggested time','Member name'],['Member 1','System overview + Bootstrap','2–3 min','________________'],['Member 2','Swiper product carousel','2 min','________________'],['Member 3','SweetAlert2 dialogs','2 min','________________'],['Member 4','Dompdf invoices + integration diagram','2–3 min','________________'],['All members','Demo, test evidence and questions','as assigned','________________']], [1800,3700,1700,2000]))

body.append(para('1. System overview',style='Heading1'))
body.append(para('Golden Crumb is a bakery storefront and management application. The browser frontend is built with React and calls a PHP REST API. The API uses MySQL for products, customers, orders and invoice records. Customers browse products, filter/search, manage a basket, register/sign in, place Cash on Delivery orders, view order history and download invoices. Admin users manage orders, products, categories, reports and customer accounts.'))
body.append(para('Architecture at a glance',style='Heading2'))
body.append(bullet('Presentation layer: React pages and custom bakery styling; Bootstrap supplies layout utilities and base controls.'))
body.append(bullet('Interactive catalogue: Swiper displays product cards in a responsive, navigable carousel.'))
body.append(bullet('Feedback/dialog layer: SweetAlert2 presents login/signup/checkout dialogs and confirmations/results.'))
body.append(bullet('Service layer: PHP REST API validates requests, applies role checks and runs order/invoice logic.'))
body.append(bullet('Data layer: MySQL stores catalogue, user, order and invoice data.'))
body.append(bullet('Document output: Dompdf renders invoice HTML into a downloadable A4 PDF on the server.'))
body.append(para('Main source locations',style='Heading2'))
body.append(table([['Area','Project location','Role'],['Frontend entry','frontend/src/main.jsx','Loads CSS/JS libraries, app styles and React root.'],['Storefront/customer routes','frontend/src/App.jsx','Catalogue, carousel, cart, authentication, account, orders and invoice download.'],['Admin UI','frontend/src/Admin.jsx','Dashboard tabs, management dialogs and invoice links.'],['Backend route/controller','backend/src/Api.php','API routing, invoice query, PDF generation and response.'],['PHP package declaration','backend/composer.json','Declares Dompdf and other backend packages.'],['Dependencies','frontend/package.json','Declares Bootstrap, Swiper and SweetAlert2 versions/ranges.']], [2600,3700,2900]))

components=[
 ('2. Bootstrap — responsive layout and base UI','COTS classification: open-source front-end framework (MIT license in installed package).','Integration locations: frontend/src/main.jsx:4-5 imports Bootstrap CSS and the JS bundle. frontend/src/App.jsx and frontend/src/Admin.jsx apply Bootstrap classes such as container, row/col, d-flex, btn, form-control, form-select, table and table-responsive. Project-specific visual identity remains in frontend/src/style.css and other custom stylesheets.','Runtime flow: React renders the page markup → Bootstrap utility/component CSS styles it → the browser viewport and grid rules determine the responsive arrangement. The JavaScript bundle supplies behaviors for supported Bootstrap widgets such as the collapsible navbar.','Why selected: quick responsive layout, familiar forms/tables/buttons and less repetitive CSS. It fits storefront and admin views.','Other worldwide application areas: business dashboards, commerce sites, education portals and SaaS administration interfaces commonly use responsive grids and form/table components; Bootstrap official examples document these generic patterns. A single authoritative public counter for how many presentations/sites use Bootstrap is not published, so this report does not invent a global count.','Risks and mitigations: (1) Bootstrap defaults can conflict with custom CSS — scope/override custom styles and inspect compiled CSS. (2) Desktop-first assumptions can break mobile layouts — check mobile/tablet widths and keyboard use. (3) Imported JS bundle can add unused code or duplicate widget behavior — import only required behavior and avoid mixing Bootstrap JS with a second controller for the same widget.','Presentation demo: show storefront layout, admin responsive table and the mobile navbar. Point to main.jsx imports and markup classes.'),
 ('3. Swiper — product carousel','COTS classification: open-source JavaScript touch slider library (MIT license in the installed package).','Integration locations: frontend/src/App.jsx:5-6 imports Autoplay/Navigation/Pagination plus Swiper/SwiperSlide. frontend/src/main.jsx:8-10 imports Swiper base/navigation/pagination CSS. The storefront product section in App.jsx maps API products into SwiperSlide elements and configures breakpoints, autoplay, navigation and pagination.','Runtime flow: API returns products → React stores/filter them → each matching product is rendered as a slide → Swiper manages slide position, touch/drag gestures, arrows, pagination and autoplay. Current setup uses a 4.5-second autoplay delay and responsive slide counts.','Why selected: a product gallery benefits from horizontal browsing, especially on mobile. Swiper gives touch controls and responsive slides without a custom slider implementation.','Other worldwide application areas: product/image galleries, news or editorial story carousels, onboarding screens, portfolios and media sliders. Official Swiper demos show these generic patterns. No defensible global presentation/site count is asserted here.','Risks and mitigations: (1) Autoplay can distract or reduce accessibility — allow user controls and consider reduced-motion behavior. (2) Large images/many slides can affect performance — use optimized images and avoid rendering an unbounded catalogue. (3) Carousel keyboard/screen-reader behavior can be difficult — test focus order, labels, touch and keyboard on real devices. (4) Incorrect CSS/module imports can leave a visually broken slider — verify module CSS and production build.','Presentation demo: show first slide, arrow/pagination navigation, automatic slide movement and mobile touch swiping.'),
 ('4. SweetAlert2 — dialogs and feedback','COTS classification: open-source JavaScript popup/dialog library (MIT license in installed package).','Integration locations: frontend/src/App.jsx imports SweetAlert2 and calls Swal.fire for sign in, registration, checkout data, order confirmation, order details/cancellation and feedback. frontend/src/Admin.jsx uses it for order status confirmation, product/category forms, customer activation and success/error results.','Runtime flow: user clicks an action → Swal.fire builds a modal from options/input markup → user confirms or cancels → code checks isConfirmed → only then sends the API request or updates UI → result is shown as success/error.','Why selected: consistent styled dialogs and confirmation flows, asynchronous validation support and clearer feedback than raw browser alert/confirm prompts.','Other worldwide application areas: account forms, destructive-action confirmations, payment/checkout messages and status notifications across web applications. Official documentation presents the library as a customizable popup replacement. No global number of uses is claimed.','Risks and mitigations: (1) Unsafe HTML interpolation can create XSS — escape user-provided values and prefer text/DOM nodes over raw HTML. (2) Modal focus/keyboard/accessibility can fail with custom markup — test focus, labels, Escape/cancel and screen readers. (3) Async requests may fail after confirmation — catch API errors and preserve form state. (4) Accidental double submission — disable/guard repeated submissions and use server-side idempotency where appropriate.','Presentation demo: sign-in dialog, cancel an order without confirming, then show a confirmation/result flow. Do not display real secrets or customer personal data.'),
 ('5. Dompdf — server-side invoice PDF','COTS classification: open-source PHP HTML-to-PDF library; dependency declared as dompdf/dompdf in backend/composer.json. It is a backend document-generation library, not a browser UI widget.','Integration locations: backend/src/Api.php routes GET /invoices/{id} to the invoice handler. The handler checks authorization, loads invoice/order/customer/items, escapes inserted text, assembles invoice HTML, calls Dompdf loadHtml(), setPaper(A4), render(), then returns application/pdf with attachment headers. The customer order-history download action is in frontend/src/App.jsx; admin order table exposes invoice links in frontend/src/Admin.jsx.','Runtime flow: customer/admin requests an authorized invoice → PHP checks role/ownership → MySQL supplies invoice data → PHP prepares HTML → Dompdf lays it out as A4 PDF → backend streams bytes → browser downloads the file.','Why selected: invoice layout can be authored as HTML and generated inside the PHP backend; no separate document-generation service is needed for this scope.','Other worldwide application areas: invoices, receipts, statements, certificates, order summaries and printable business reports. Dompdf official documentation describes HTML-to-PDF conversion; use cases are generic and do not establish a worldwide count.','Risks and mitigations: (1) Dompdf supports a subset of modern CSS; browser-perfect CSS may render differently — keep invoice markup simple and test page breaks/fonts. (2) Untrusted HTML or remote resources can create security/SSRF risk — escape values, disable remote resources unless needed and authorize every invoice. (3) Large documents/images can consume memory/time — bound content and optimize images. (4) Missing Composer vendor files break generation — run composer install and keep runtime class checks/error handling.','Presentation demo: use a test order, download invoice and point out invoice number, item rows, subtotal/delivery/total and A4 PDF output.')
]
for title,classification,loc,flow,why,world,risks,demo in components:
    body.append(para(title,style='Heading1'))
    for label,text in [('Classification',classification),('Where integrated',loc),('How the flow works',flow),('Why chosen',why),('Wider use',world),('Risks and mitigations',risks),('Demo cue',demo)]:
        body.append(para(label,style='Heading2'))
        body.append(para(text))

body.append(para('6. Combined module interaction and data flow',style='Heading1'))
body.append(para('The front-end OTS packages support specific user-interface responsibilities. They do not replace the React application logic, PHP API authorization/business rules or MySQL persistence. Dompdf runs only on the backend invoice path. The backend remains the authority for stock, order totals, access rights and invoice data.'))
body.append(table([['Integration step','What happens'],['1. Browse','React requests product data from PHP API; Bootstrap styles the responsive layout; Swiper presents product cards.'],['2. Interact','SweetAlert2 gathers input/confirms sensitive UI actions. React sends the resulting request to PHP.'],['3. Process','PHP validates session/role and business rules; reads/writes MySQL.'],['4. Invoice','Authorized invoice request loads saved order data; Dompdf converts HTML to PDF.'],['5. Return','PDF bytes are returned as a download; React/browser handles the file.']], [2200,6800]))
body.append(para('Integration wrapper and error handling',style='Heading2'))
body.append(bullet('Bootstrap wrapper: stylesheet/JS imports in the React entry plus Bootstrap classes in app markup; custom CSS supplies brand styling.'))
body.append(bullet('Swiper wrapper: React Swiper/SwiperSlide components and explicit modules/options inside the catalogue section.'))
body.append(bullet('SweetAlert2 wrapper: shared alert helper and per-action Swal.fire configuration; confirm result gates mutation requests.'))
body.append(bullet('Dompdf wrapper: invoice route/handler gathers trusted database data, escapes displayed values, creates the PDF and sends the appropriate response.'))
body.append(bullet('Configuration/credentials: backend/public/index.php loads environment settings from the root .env with phpdotenv; .env is ignored by Git. Keep database/SMTP secrets out of source and public evidence.'))
body.append(para('Known integration issue found and fixed during preparation',style='Heading2'))
body.append(para('Two defects were found and fixed during integration preparation. First, the storefront rendered blank because category buttons referenced an undefined categories variable; category options are now derived from loaded products. Second, the mobile hero text overflowed and the navbar toggle icon was not visible; responsive font/width rules and an explicit Bootstrap icon were added. A readability pass also increased small text throughout storefront and admin screens; the new scale is in frontend/src/readability.css. The Vite production build passes, and desktop/mobile browser screenshots plus UI interaction outputs are included in docs/evidence/. Remaining manual cases are clearly marked in the workbook.'))
body.append(para('7. Test execution, evidence and team contribution',style='Heading1'))
body.append(para('The companion workbook has one worksheet per OTS component, with five frontend-driven test cases each and the requested fields: input, expected result, actual result, evidence and status. Students follow the visible UI steps and take screenshots of the running system. Dompdf is a backend library, but its cases begin from the customer order-history interface; real download checks remain pending until a test order exists. Never mark a pending case PASS without running it and attaching evidence.'))
body.append(table([['Evidence artifact','Purpose'],['docs/evidence/storefront-mobile.png','Responsive UI screenshot.'],['docs/evidence/bootstrap-category-filter.png','Visible frontend category-filter result.'],['docs/evidence/swiper-products.png','Product carousel screenshot.'],['docs/evidence/sweetalert-login.png','Sign-in dialog shown by the frontend.'],['docs/evidence/sweetalert-signup.png','Registration dialog shown by the frontend.'],['docs/evidence/sweetalert-invalid-login.png','Frontend validation/error feedback.'],['docs/evidence/sweetalert-remove-confirm.png','Basket removal confirmation and cancel flow.'],['docs/evidence/customer-orders-signed-out.png','Frontend access gate for customer orders.'],['docs/evidence/dompdf-smoke.pdf','Synthetic render support evidence only; not a customer invoice download.'],['docs/Golden_Crumb_OTS_Integration_Test_Cases_FINAL_20261214_v4.xlsx','Five UI-focused cases per component with status and screenshot evidence paths.']], [4300,4700]))
body.append(para('Suggested team log: after each rehearsal, record member name, date, component, commit/changed files, test IDs executed, evidence filenames and any defects fixed. Use Git history or a group contribution sheet for honest contribution records; do not assign work retrospectively.'))
body.append(para('Defect report',style='Heading2'))
body.append(table([['ID','Defect','Severity','Resolution','Status'],['D-01','Undefined category list caused blank storefront.','Critical','Derive categories from loaded catalogue data.','Fixed'],['D-02','Mobile hero overflow and unclear navbar toggle.','Major','Add small-screen width/font rules and a visible menu icon.','Fixed']], [900,2600,1000,3300,1100]))
body.append(para('8. References and wider-use evidence',style='Heading1'))
references=[
 'Bootstrap documentation: https://getbootstrap.com/docs/5.3/getting-started/introduction/ — framework setup and examples.',
 'Swiper documentation/demos: https://swiperjs.com/demos — carousel modules and interaction examples.',
 'SweetAlert2 documentation: https://sweetalert2.github.io/ — popup API and examples.',
 'Dompdf project: https://github.com/dompdf/dompdf — PHP HTML-to-PDF library and installation/use notes.',
 'Dompdf documentation: https://dompdf.net/documentation — load HTML, render and output PDF workflow.',
 'Project package manifest: frontend/package.json and backend/composer.json; installed versions are resolved by package-lock.json and composer.lock.'
]
for ref in references: body.append(bullet(ref))
body.append(para('Global adoption note: These libraries are used in web-development contexts around the world, but public sources do not provide one comparable audited total of sites or classroom presentations for all four. This document describes common application patterns and links to primary documentation instead of inventing totals.',italic=True,color='666666'))

# The integration diagram is deliberately placed on the final page.
body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
body.append(para('FINAL PAGE — MODULE INTEGRATION DIAGRAM',bold=True,color='30221D',size=30,align='center',after=240))
body.append(para('Golden Crumb Online Bakery | component boundaries and request/data flow',color='654638',size=21,align='center',after=220))
diagram=[
 ['CUSTOMER / ADMIN','REACT BROWSER APPLICATION','PHP REST API + MYSQL'],
 ['Customer browses, searches, orders; admin manages catalogue/orders.','React state + routes\n\nBootstrap: responsive layout and controls\n\nSwiper: product slide presentation\n\nSweetAlert2: input, confirm, success/error feedback','Routes and wrappers\n\nAuthentication + role/ownership checks\n\nOrder/stock business rules\n\nMySQL: products, users, orders, invoice records'],
 ['1. Browser action','2. React sends API request over HTTP/JSON','3. PHP validates and reads/writes data'],
 ['<-- user action / rendered UI -->','<---- API request / JSON response ---->','<---- SQL query / result ---->'],
 ['INVOICE DOWNLOAD','DOMPDF INVOICE MODULE','PDF RESPONSE'],
 ['Customer/admin selects an authorized invoice.','GET /api/invoices/{id}\n\nLoad saved invoice/order/items\n\nEscape displayed values\n\nHTML -> Dompdf -> A4 PDF','PHP returns application/pdf attachment.\n\nBrowser downloads invoice PDF.'],
 ['4. Download action','5. Authorized route invokes Dompdf','6. PDF bytes returned to browser']
]
body.append(table(diagram,[2800,3600,3600]))
body.append(para('Primary flow: Browser interaction -> React + OTS UI libraries -> PHP API wrapper -> MySQL business data. Invoice flow: authorized invoice request -> PHP invoice handler -> Dompdf HTML-to-PDF rendering -> PDF download.',bold=True,color='654638',size=20,after=180))
body.append(para('Trust boundary: OTS UI components improve presentation and interaction; PHP enforces authorization and business rules. MySQL is the persisted source of order data. Dompdf receives server-assembled invoice HTML and emits a PDF.',italic=True,color='555555',size=18))

doc_xml='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="'+W+'" xmlns:r="'+R+'"><w:body>'+''.join(body)+'<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="850" w:right="900" w:bottom="850" w:left="900" w:header="400" w:footer="400" w:gutter="0"/></w:sectPr></w:body></w:document>'
styles='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="21"/><w:color w:val="30221D"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="100" w:line="280" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="300" w:after="130"/></w:pPr><w:rPr><w:b/><w:color w:val="654638"/><w:sz w:val="30"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="180" w:after="70"/></w:pPr><w:rPr><w:b/><w:color w:val="8A5A3C"/><w:sz w:val="23"/></w:rPr></w:style></w:styles>'''
doc_path=DOCS/'Golden_Crumb_OTS_Group_Presentation_FINAL_20261214_v4.docx'
with ZipFile(doc_path,'w',ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','''<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>''')
    z.writestr('_rels/.rels','''<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>''')
    z.writestr('word/document.xml',doc_xml)
    z.writestr('word/styles.xml',styles)

# XLSX workbook writer: inline strings avoid shared-string complexity.
sheet_names=['Read Me']+list(tests.keys())
def col(n):
    s=''
    while n:
        n,r=divmod(n-1,26); s=chr(65+r)+s
    return s
def xcell(ref,value,style=0):
    text=escape(str(value))
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>'
def worksheet(rows,widths,filter_ref=None):
    out=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>']
    for i,w in enumerate(widths,1): out.append(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>')
    out.append('</cols><sheetData>')
    for ri,row in enumerate(rows,1):
        out.append(f'<row r="{ri}" customHeight="1" ht="{34 if ri==1 else 54}">')
        for ci,val in enumerate(row,1): out.append(xcell(f'{col(ci)}{ri}',val,1 if ri==1 else 2))
        out.append('</row>')
    out.append('</sheetData>')
    if filter_ref: out.append(f'<autoFilter ref="{filter_ref}"/>')
    out.append('<pageMargins left="0.25" right="0.25" top="0.5" bottom="0.5" header="0.2" footer="0.2"/></worksheet>')
    return ''.join(out)

readme=[['Golden Crumb — OTS Integration Test Workbook'],['Snapshot date','14 December 2026'],['System under test','Golden Crumb Online Bakery Management System'],['Components','Bootstrap; Swiper; SweetAlert2; Dompdf'],['How to use','For each case follow the frontend steps, record what you see, save the requested system screenshot under docs/evidence/, then update Actual result and Status.'],['Status rule','PASS means that UI interaction was actually run and its expected result observed. NOT RUN means the case still needs manual frontend execution.'],['Important limitation','Dompdf runs on the backend, but these Dompdf test cases start from customer-facing order-history UI. Synthetic PDF smoke is supporting evidence only, not proof of invoice download through the frontend.'],['Environment snapshot','Frontend UI checks captured: responsive layout, nav toggle, category filter, carousel, sign-in/signup/error dialogs, remove confirmation, signed-out order gate. Real invoice download remains pending until an existing demo order is available.'],['Evidence folder','docs/evidence/'],['Sheets','Read Me; 5 frontend cases per each of 4 components; 3 combined frontend integration cases; defect report.'],['Owner','Each group member should own one component sheet and present its tests/evidence.']]
workbook_sheets=[('Read Me',readme,[26,110],None)]
for name,rows in tests.items():
    values=[['Test ID','Test case','Input','Expected result','Actual result','Status','Evidence']]
    values += [list(r) for r in rows]
    workbook_sheets.append((name,values,[12,32,48,52,60,30,68],f'A1:G{len(values)}'))
integration_values=[['Test ID','Test case','Input','Expected result','Actual result','Status','Evidence']]+[list(x) for x in integration_tests]
workbook_sheets.append(('Integration',integration_values,[12,36,52,54,68,34,72],f'A1:G{len(integration_values)}'))
defect_values=[['Defect ID','Title','Severity','Observed result','Fix / action','Status','Evidence']]+[list(x) for x in defect_rows]
workbook_sheets.append(('Defects',defect_values,[12,38,16,64,58,18,65],f'A1:G{len(defect_values)}'))
rels=[]; sheet_overrides=[]
for i,(name,_,_,_) in enumerate(workbook_sheets,1):
    rels.append(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>')
    sheet_overrides.append(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')
wb='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join(f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i,(n,_,_,_) in enumerate(workbook_sheets,1))+'</sheets></workbook>'
styles_x='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Aptos"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Aptos"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF654638"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="2"><border/><border><left style="thin"><color rgb="FFD8CFC7"/></left><right style="thin"><color rgb="FFD8CFC7"/></right><top style="thin"><color rgb="FFD8CFC7"/></top><bottom style="thin"><color rgb="FFD8CFC7"/></bottom></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf><xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'''
xlsx_path=DOCS/'Golden_Crumb_OTS_Integration_Test_Cases_FINAL_20261214_v4.xlsx'
with ZipFile(xlsx_path,'w',ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'+''.join(sheet_overrides)+'</Types>')
    z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    z.writestr('xl/workbook.xml',wb)
    z.writestr('xl/_rels/workbook.xml.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(rels)+f'<Relationship Id="rId{len(rels)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    z.writestr('xl/styles.xml',styles_x)
    for i,(_,rows,widths,filt) in enumerate(workbook_sheets,1): z.writestr(f'xl/worksheets/sheet{i}.xml',worksheet(rows,widths,filt))

print(f'Created {doc_path}')
print(f'Created {xlsx_path}')
print(f'Dompdf smoke evidence: {dompdf_log.strip()}')
