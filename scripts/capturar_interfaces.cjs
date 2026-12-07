// Capturas reales autorizadas, restringidas a las dos interfaces loopback.
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(path.join(process.env.USERPROFILE, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
const root = process.cwd();
const mode = process.argv[2] || 'grafana';
const output = path.join(root, 'evidencias/capturas', mode);
fs.mkdirSync(output, {recursive:true});
const origins = new Set(['http://127.0.0.1:3010', 'http://127.0.0.1:18080']);
const allowed = value => {try {return origins.has(new URL(value).origin);} catch{return false;}};
const executablePath = process.env.INUDI_CHROME || [
  path.join(process.env.PROGRAMFILES || 'C:/Program Files','Google/Chrome/Application/chrome.exe'),
  path.join(process.env['PROGRAMFILES(X86)'] || 'C:/Program Files (x86)','Google/Chrome/Application/chrome.exe')
].find(fs.existsSync);
if (!executablePath) throw new Error('No se encontró Chrome; indicar INUDI_CHROME.');

(async()=>{
  const log = {fecha_utc:new Date().toISOString(),mecanismo:'Playwright sobre las interfaces reales, con autorización explícita', solicitudes_bloqueadas:[], errores:[], capturas:[]};
  let browser;
  try {
    browser = await chromium.launchPersistentContext(path.join(root,'tmp/capturas/perfil-'+mode), {
      executablePath, headless:true, viewport:{width:1600,height:1050}, deviceScaleFactor:1,
      args:['--disable-gpu','--renderer-process-limit=1','--disable-background-networking','--disable-extensions','--js-flags=--max-old-space-size=192']
    });
    await browser.route('**/*', async route=>{
      const url=route.request().url();
      if (allowed(url) || /^(data|blob):/.test(url)) await route.continue();
      else {log.solicitudes_bloqueadas.push(url);await route.abort();}
    });
    const page=await browser.newPage();
    page.on('pageerror',e=>log.errores.push(String(e)));
    const url=mode==='grafana' ? 'http://127.0.0.1:3010/d/inudi-servicios/inudi?kiosk' : 'http://127.0.0.1:18080/';
    if(!allowed(url))throw new Error('URL fuera del alcance autorizado');
    await page.goto(url,{waitUntil:'domcontentloaded',timeout:120000});
    if(mode==='grafana') {
      await page.getByText('Disponibilidad del servicio',{exact:true}).waitFor({timeout:120000});
      await page.waitForLoadState('networkidle',{timeout:45000}).catch(()=>{});
      fs.writeFileSync(path.join(output,'texto-pantalla.txt'),await page.locator('body').innerText());
      await page.screenshot({path:path.join(output,'01-panel-superior.png'),fullPage:false});
      log.capturas.push({archivo:'01-panel-superior.png',url:page.url(),descripcion:'Parte superior del panel real'});
      await page.mouse.wheel(0,750);
      await page.waitForTimeout(1200);
      await page.screenshot({path:path.join(output,'02-panel-inferior.png'),fullPage:false});
      log.capturas.push({archivo:'02-panel-inferior.png',url:page.url(),descripcion:'Parte inferior del panel real'});
    } else {
      await page.waitForLoadState('networkidle',{timeout:30000}).catch(()=>{});
      fs.writeFileSync(path.join(output,'historial.html'),await page.content());
      fs.writeFileSync(path.join(output,'texto-historial.txt'),await page.locator('body').innerText());
      await page.screenshot({path:path.join(output,'01-historial.png'),fullPage:true});
      log.capturas.push({archivo:'01-historial.png',url:page.url(),descripcion:'Historial real de Spark'});
      await page.locator('a[href*="/history/"][href$="/jobs/"]').first().click();
      await page.waitForLoadState('networkidle');
      fs.writeFileSync(path.join(output,'trabajos.html'),await page.content());
      fs.writeFileSync(path.join(output,'texto-trabajos.txt'),await page.locator('body').innerText());
      await page.screenshot({path:path.join(output,'02-trabajos.png'),fullPage:true});
      log.capturas.push({archivo:'02-trabajos.png',url:page.url(),descripcion:'Trabajos de la ejecución conservada'});
      await page.locator('a[href*="/jobs/job/?id="]').first().click();
      await page.waitForLoadState('networkidle');
      fs.writeFileSync(path.join(output,'trabajo.html'),await page.content());
      fs.writeFileSync(path.join(output,'texto-trabajo.txt'),await page.locator('body').innerText());
      const dag = page.locator('#dag-viz-graph');
      if(await dag.count()) {
        await page.locator('#job-dag-viz').click();
        await page.waitForTimeout(1500);
        await dag.screenshot({path:path.join(output,'03-dag.png')});
        log.capturas.push({archivo:'03-dag.png',url:page.url(),descripcion:'DAG real, captura directa del elemento de la interfaz'});
      } else throw new Error('No aparece el DAG real en la interfaz');
      await page.screenshot({path:path.join(output,'04-detalle-trabajo.png'),fullPage:true});
      log.capturas.push({archivo:'04-detalle-trabajo.png',url:page.url(),descripcion:'Detalle del trabajo conservado'});
    }
    log.url_final=page.url();
    if(!allowed(log.url_final))throw new Error('Redirección fuera del alcance');
    log.captura_real=true;
  } catch(error) {log.error=String(error);process.exitCode=1;}
  finally {if(browser)await browser.close();fs.writeFileSync(path.join(output,'capturas.json'),JSON.stringify(log,null,2));console.log(JSON.stringify(log));}
})();
