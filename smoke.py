"""Optional browser test. Run the README server first."""
from playwright.sync_api import sync_playwright
import json, subprocess, sys
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1280,'height':900})
    page.goto('http://127.0.0.1:8080')
    page.wait_for_selector('button.err',timeout=4000)
    page.screenshot(path='demo.png',full_page=True)
    page.set_viewport_size({'width':360,'height':800})
    with page.expect_download() as download:
        page.click('a[download]')
    from pathlib import Path
    assert download.value.path().read_bytes()==Path('report.json').read_bytes()
    seen=set()
    page.select_option('#budget','40')
    for text in ['Read one file','Read and compare files. '*50,'Read and compare files. '*27]:
        page.fill('#task',text)
        result=json.loads(subprocess.check_output([sys.executable,'iq.py','predict',text,'--review','40']))
        assert page.inner_text('#score')==format(result['score'],'.3f')
        assert page.inner_text('#decision')==result['action']
        seen.add(result['action'])
    print(seen)
    assert len(seen)==3
    page.select_option('#domain','railway_system')
    page.select_option('#method','Nunca')
    page.click('button.err >> nth=1')
    print(page.inner_text('#ids'))
    assert sum(map(int,page.locator('button').all_text_contents()))==6
    page.set_viewport_size({'width':360,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth<=360')
    b.close()
