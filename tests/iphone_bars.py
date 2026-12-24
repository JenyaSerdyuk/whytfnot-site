# Real swipes in Safari of the iPhone simulator: do the status bar and the address bar go dark together with the dark scenes.
# Native gestures only, nothing is run inside the page. Pictures are looked at by eye and measured by tests on the pictures.
import json,os,subprocess,time,traceback
from appium import webdriver
from appium.options.ios import XCUITestOptions
OUT=os.environ.get('OUT','/tmp/iphone');os.makedirs(OUT,exist_ok=True);log=open(OUT+'/log.txt','w')
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
def sh(*a):return subprocess.run(a,capture_output=True,text=True)
say(sh('xcodebuild','-version').stdout)
D=json.loads(sh('xcrun','simctl','list','devices','available','-j').stdout)['devices']
AL=sorted([([int(z) for z in k.split('iOS-')[1].split('-')],x) for k,v in D.items() if 'iOS' in k for x in v if x['name'].startswith('iPhone')],key=lambda p:p[0])
say([('.'.join(map(str,v)),x['name']) for v,x in AL])
def pick(want):return ([p for p in AL if p[1]['name'].startswith(want)] or AL)[-1]
for want,pages in(('iPhone 17 Pro',('','old/')),):
    v,dev=pick(want);u=dev['udid'];say('=====',dev['name'],v)
    o=XCUITestOptions();o.load_capabilities({'platformName':'iOS','appium:automationName':'XCUITest','appium:udid':u,'appium:deviceName':dev['name'],'appium:platformVersion':'.'.join(map(str,v[:2])),'appium:bundleId':'com.apple.mobilesafari','appium:wdaLaunchTimeout':600000,'appium:wdaConnectionTimeout':600000,'appium:simulatorStartupTimeout':600000,'appium:newCommandTimeout':600,'appium:noReset':True})
    d=None
    for i in range(3):
        try:d=webdriver.Remote('http://127.0.0.1:4723',options=o);break
        except Exception as e:say('start again:',str(e)[:500]);time.sleep(5)
    if not d:continue
    try:
        s=d.get_window_size();W,H=s['width'],s['height'];say('screen',W,H)
        def pic(t):sh('xcrun','simctl','io',u,'screenshot','--type=jpeg',f'{OUT}/{t}.jpg')
        def swipe(up=True):
            a,b=(H*.68,H*.30) if up else (H*.32,H*.70)
            d.execute_script('mobile: dragFromToWithVelocity',{'fromX':W/2,'fromY':a,'toX':W/2,'toY':b,'pressDuration':.02,'holdDuration':.02,'velocity':1400});time.sleep(3.2)
        for p in pages:
            n=p.strip('/') or 'new';sh('xcrun','simctl','openurl',u,'http://localhost:8123/'+p+f'?t={int(time.time())}');time.sleep(14);pic(n+'_00')
            for k in range(1,19):swipe();pic(f'{n}_{k:02d}')
            for k in range(19,23):swipe(False);pic(f'{n}_{k:02d}u')
            say(n,'done')
        # turned on its side, at the start and one swipe later
        d.orientation='LANDSCAPE';time.sleep(3);W,H=H,W;sh('xcrun','simctl','openurl',u,f'http://localhost:8123/?s={int(time.time())}');time.sleep(12);pic('side_00')
        for k in range(1,20):swipe();pic(f'side_{k:02d}')
    except Exception:say(traceback.format_exc()[-1500:]);pic('stopped')
    try:d.quit()
    except Exception:pass
