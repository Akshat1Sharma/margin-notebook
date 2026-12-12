from playwright.sync_api import sync_playwright
from pathlib import Path
import json
base=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':1440,'height':1050},accept_downloads=True);page=c.new_page(); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((base/'review.html').read_text());page.wait_for_function("document.querySelector('#title').textContent !== 'Your study library'",timeout=10000);page.locator('#pocTab').click();page.locator('#developerTab').click();page.locator('#devSource').fill('public class Main { public static void main(String[] a){System.out.println(42);} }');page.locator('#devStdin').fill('123');page.locator('#devOutput').fill('42');page.locator('#devRepo').fill('example/margin-poc-workspace');page.locator('#devRepo').press('Tab');assert 'the-java-platform' in page.locator('#devPath').inner_text()
 page.screenshot(path='/tmp/Margin_V4_Preview.png',full_page=False)
 page.locator('#notesTab').click();assert page.locator('#devPanel').is_hidden();page.locator('#pocTab').click();page.locator('#developerTab').click();assert '42' in page.locator('#devSource').input_value();assert page.locator('#devOutput').input_value()=='42'
 page.locator('#next').click();page.locator('#pocTab').click();page.locator('#developerTab').click();assert page.locator('#devSource').input_value()==''
 page.locator('#prev').click();page.locator('#prev').click();page.locator('#developerTab').click();assert page.locator('#devOutput').input_value()=='42'
 page.evaluate("window.savedBlobs=[];URL.createObjectURL=(blob)=>{window.savedBlobs.push(blob);return 'blob:mock'};HTMLAnchorElement.prototype.click=function(){window.lastLink=this.href}")
 page.locator('#backup').click();page.get_by_role('button',name='Download full notebook backup (.margin.json)').click();page.wait_for_function('window.savedBlobs.length===1');backup=page.evaluate('window.savedBlobs[0].text()');data=json.loads(backup);assert any(x['data'].get('dev',{}).get('output')=='42' for x in data['pages']);page.locator('#dialogClose').click()
 page.locator('#devLaunch').click();assert page.evaluate('window.lastLink')=='https://codespaces.new/example/margin-poc-workspace?quickstart=1'
 page2=c.new_page();page2.set_content((base/'review.html').read_text());page2.wait_for_function("document.querySelector('#title').textContent !== 'Your study library'");page2.locator('#backupFile').set_input_files({'name':'test.margin.json','mimeType':'application/json','buffer':backup.encode()});page2.wait_for_function("document.querySelector('#toast').textContent.includes('Backup merged')");page2.locator('#pocTab').click();page2.locator('#developerTab').click();assert page2.locator('#devOutput').input_value()=='42';assert not errors,errors
 print('Isolated review browser: topic isolation, code/input/output, backup restore and launch URL passed')
 b.close()
