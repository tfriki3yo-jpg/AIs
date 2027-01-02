import os
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, subprocess,sys
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--allow-file-access-from-files','--enable-unsafe-swiftshader'])
    page=browser.new_page()
    page.on('pageerror',lambda e:print(e,flush=True))
    page.goto(Path('lab.html').resolve().as_uri()+'?render')
    page.wait_for_function('typeof window.draw==="function"',timeout=8000)
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-r','24','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE) as enc:
        for i in range(27*24):
            data=page.evaluate("t=>{draw(t);return document.querySelector('canvas').toDataURL('image/jpeg',.96).split(',')[1]}",i/24)
            frame=base64.b64decode(data)
            if i in [0,240,480]:Path(f'/tmp/check{i}.jpg').write_bytes(frame)
            enc.stdin.write(frame)
        enc.stdin.close()
        assert enc.wait()==0
    browser.close()
