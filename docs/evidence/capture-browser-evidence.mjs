import { writeFile } from 'node:fs/promises';

const targets = await (await fetch('http://localhost:9222/json/list')).json();
const page = targets.find(x => x.type === 'page' && x.url.startsWith('http://localhost:5176/'));
if (!page) throw new Error('Open the Golden Crumb page in headless Chrome on port 9222 first.');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve, reject) => { ws.addEventListener('open', resolve, { once: true }); ws.addEventListener('error', reject, { once: true }); });
let nextId = 0;
const pending = new Map();
ws.addEventListener('message', event => {
  const msg = JSON.parse(event.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
});
const cdp = (method, params = {}) => new Promise(resolve => {
  const id = ++nextId; pending.set(id, resolve); ws.send(JSON.stringify({ id, method, params }));
});
const evaluate = async expression => (await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.result.value;

await cdp('Page.enable');
await cdp('Emulation.setDeviceMetricsOverride', { width: 1365, height: 900, deviceScaleFactor: 1, mobile: false });
await cdp('Page.reload', { ignoreCache: true });
await new Promise(r => setTimeout(r, 1500));
const desktopShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./storefront-desktop.png', import.meta.url), Buffer.from(desktopShot.result.data, 'base64'));
await evaluate(`document.querySelector('#products')?.scrollIntoView({block:'start'})`);
await new Promise(r => setTimeout(r, 600));
const swiperShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./swiper-products.png', import.meta.url), Buffer.from(swiperShot.result.data, 'base64'));
await cdp('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
await cdp('Page.reload', { ignoreCache: true });
await new Promise(r => setTimeout(r, 2200));
const metrics = await evaluate(`({viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,bodyWidth:document.body.scrollWidth,heroHeadingWidth:document.querySelector('.hero h1')?.getBoundingClientRect().width,menuToggle:!!document.querySelector('.navbar-toggler'),products:document.querySelectorAll('.swiper-slide').length})`);
const shot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./storefront-mobile.png', import.meta.url), Buffer.from(shot.result.data, 'base64'));
console.log('MOBILE_METRICS=' + JSON.stringify(metrics));

await evaluate(`document.querySelector('.navbar-toggler')?.click()`);
await new Promise(r => setTimeout(r, 500));
const navbar = await evaluate(`({expanded:document.querySelector('.navbar-toggler')?.getAttribute('aria-expanded'),visible:!!document.querySelector('#nav .nav-link')&&getComputedStyle(document.querySelector('#nav')).display!=='none'})`);
console.log('NAVBAR=' + JSON.stringify(navbar));
const navShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./bootstrap-nav-mobile.png', import.meta.url), Buffer.from(navShot.result.data, 'base64'));
await evaluate(`document.querySelector('.navbar-toggler')?.click()`);
await new Promise(r => setTimeout(r, 500));

const activeBefore = await evaluate(`({index:document.querySelector('.swiper')?.swiper?.activeIndex,autoplay:document.querySelector('.swiper')?.swiper?.autoplay?.running})`);
await evaluate(`document.querySelector('.swiper-button-next')?.click()`);
await new Promise(r => setTimeout(r, 500));
const afterNext = await evaluate(`document.querySelector('.swiper')?.swiper?.activeIndex`);
await new Promise(r => setTimeout(r, 4800));
const afterAutoplay = await evaluate(`document.querySelector('.swiper')?.swiper?.activeIndex`);
console.log('SWIPER=' + JSON.stringify({ activeBefore, afterNext, afterAutoplay }));

await evaluate(`[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Sign in')?.click()`);
await new Promise(r => setTimeout(r, 350));
const alert = await evaluate(`document.querySelector('.swal2-popup')?.innerText || 'SweetAlert2 dialog not found'`);
console.log('SWEETALERT_DIALOG=' + JSON.stringify(alert));
const alertShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./sweetalert-login.png', import.meta.url), Buffer.from(alertShot.result.data, 'base64'));
await evaluate(`document.querySelector('#sw-email').value='invalid-user@example.test';document.querySelector('#sw-pass').value='incorrect-password';document.querySelector('.swal2-confirm').click()`);
await new Promise(r => setTimeout(r, 1000));
const loginError = await evaluate(`document.querySelector('.swal2-popup')?.innerText || 'No error dialog shown'`);
console.log('INVALID_LOGIN_RESULT=' + JSON.stringify(loginError));
const errorShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./sweetalert-invalid-login.png', import.meta.url), Buffer.from(errorShot.result.data, 'base64'));

await evaluate(`document.querySelector('.swal2-confirm')?.click()`);
await new Promise(r => setTimeout(r, 250));
await cdp('Page.navigate', { url: 'http://localhost:5176/' });
await new Promise(r => setTimeout(r, 1600));
await evaluate(`document.querySelectorAll('.category-chip')[4]?.click()`);
await new Promise(r => setTimeout(r, 350));
const categoryResult = await evaluate(`({selected:document.querySelector('.category-chip.active')?.innerText,slideCount:document.querySelectorAll('.swiper-slide').length,visibleProducts:[...document.querySelectorAll('.swiper-slide-active h3')].map(x=>x.innerText)})`);
const categoryShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./bootstrap-category-filter.png', import.meta.url), Buffer.from(categoryShot.result.data, 'base64'));
console.log('CATEGORY_FILTER=' + JSON.stringify(categoryResult));

await evaluate(`document.querySelectorAll('.swiper-pagination-bullet')[2]?.click()`);
await new Promise(r => setTimeout(r, 400));
const paginationIndex = await evaluate(`document.querySelector('.swiper')?.swiper?.activeIndex`);
const paginationShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./swiper-pagination.png', import.meta.url), Buffer.from(paginationShot.result.data, 'base64'));
console.log('SWIPER_PAGINATION_INDEX=' + paginationIndex);

await evaluate(`[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Create account')?.click()`);
await new Promise(r => setTimeout(r, 350));
const signupText = await evaluate(`document.querySelector('.swal2-popup')?.innerText || 'Registration dialog not found'`);
const signupShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./sweetalert-signup.png', import.meta.url), Buffer.from(signupShot.result.data, 'base64'));
console.log('SIGNUP_DIALOG=' + JSON.stringify(signupText));
await evaluate(`document.querySelector('.swal2-cancel')?.click()`);
await new Promise(r => setTimeout(r, 250));

await evaluate(`document.querySelector('.swiper-button-next')?.click()`);
await new Promise(r => setTimeout(r, 350));
await evaluate(`document.querySelector('.btn-add')?.click()`);
await new Promise(r => setTimeout(r, 300));
await evaluate(`document.querySelector('.swal2-confirm')?.click()`);
await new Promise(r => setTimeout(r, 250));
await evaluate(`document.querySelector('a[href="/cart"]')?.click()`);
await new Promise(r => setTimeout(r, 300));
await evaluate(`document.querySelector('button[aria-label="Remove"]')?.click()`);
await new Promise(r => setTimeout(r, 350));
const removeConfirm = await evaluate(`document.querySelector('.swal2-popup')?.innerText || 'Remove confirmation not found'`);
const removeShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./sweetalert-remove-confirm.png', import.meta.url), Buffer.from(removeShot.result.data, 'base64'));
await evaluate(`document.querySelector('.swal2-cancel')?.click()`);
await new Promise(r => setTimeout(r, 350));
const cartAfterCancel = await evaluate(`document.querySelectorAll('.cart-line').length`);
console.log('REMOVE_CONFIRM=' + JSON.stringify({ dialog: removeConfirm, cartLinesAfterCancel: cartAfterCancel }));

await cdp('Page.navigate', { url: 'http://localhost:5176/orders' });
await new Promise(r => setTimeout(r, 500));
const signedOutOrders = await evaluate(`document.body.innerText.includes('Sign in to view your orders')`);
const ordersShot = await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
await writeFile(new URL('./customer-orders-signed-out.png', import.meta.url), Buffer.from(ordersShot.result.data, 'base64'));
console.log('SIGNED_OUT_ORDERS_GATE=' + signedOutOrders);
ws.close();
