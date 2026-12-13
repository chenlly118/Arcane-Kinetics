"""Render original mono sound effects. No sample input. Requires numpy, scipy and FFmpeg."""
from pathlib import Path
import json
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'src/main/resources/assets/create_spellbook'
OUT=ASSETS/'sounds/spell'
RATE=48000
TAU=np.pi*2
RNG=np.random.default_rng(32841)
LABELS={
    'gear_release':('齿轮飞弹弹出','Arcane cog launches'),
    'gear_flight':('飞轮掠过','Cog whirs'),
    'gear_hit':('齿轮崩裂','Cog shatters'),
    'fan_open':('风炉点燃','Bellows ignite'),
    'fan_flow':('风炉运转','Bellows hum'),
    'fan_heat':('热浪翻涌','Heat surges'),
    'fan_reverse':('风炉换向','Airflow reverses'),
    'fan_close':('风炉熄火','Bellows wind down'),
    'press_wind':('冲模蓄力','Press winds up'),
    'press_release':('冲模解锁','Press unlatches'),
    'press_hit':('冲模砸落','Press slams'),
    'saw_spin':('锯片旋转','Saw spins'),
    'saw_bite':('锯齿切入','Saw teeth bite'),
    'drill_turn':('钻头旋进','Drill whirs'),
    'mill_roll':('粉碎轮滚动','Crushing wheel rumbles'),
    'ratchet':('曲柄传动','Crank turns'),
    'stoke':('炉火升腾','Burner flares'),
    'spring':('置物台弹起','Ejector springs'),
    'piston_air':('活塞排气','Piston vents'),
    'plate_lock':('黄铜甲片扣合','Brass plates lock'),
    'arm_servo':('机械臂展开','Mechanical arm unfolds'),
    'claw_snap':('机械爪闭合','Mechanical claw snaps'),
    'master_start':('机械大师启动','Mechanical master engages'),
}


def timeline(seconds):
    return np.arange(round(seconds*RATE))/RATE


def tone(t,freq):
    return np.sin(TAU*freq*t)


def fall(t,f0,f1,tau):
    return np.sin(TAU*(f1*t+(f0-f1)*tau*(1-np.exp(-t/tau))))


def air(t,lo,hi):
    # Periodic filter state after a full warm-up for seamless sustained voices.
    noise=RNG.standard_normal(len(t))
    filt=butter(3,[lo,hi],fs=RATE,btype='bandpass',output='sos')
    x=sosfilt(filt,np.tile(noise,2))[len(t):]
    return x/np.std(x)


def env(t,decay,attack=.001):
    t=np.maximum(0,t)
    return (1-np.exp(-t/attack))*np.exp(-t/decay)


def bell(t,base,decay):
    return sum(g*tone(t,base*r)*env(t,decay/(r**.54)) for r,g in
               [(1,1),(1.014,.37),(1.486,.56),(2.71,.31),(4.33,.11),(5.82,.05)])


def latch(t,pitch):
    return (.74*fall(t,pitch*2,pitch,.006)+.38*air(t,650,4800))*env(t,.017,.0004)+.27*bell(t,pitch*1.44,.052)


def encode(name,x,loop=False):
    if not loop:
        t=timeline(len(x)/RATE)
        x*=np.minimum(1,t/.001)*np.minimum(1,(t[-1]-t)/.035)**2
        # Early wall reflections, mixed in mono before positional playback.
        dry=x.copy()
        for sec,g in [(.023,.12),(.039,-.084),(.061,.05)]:
            n=round(sec*RATE)
            x[n:]+=g*dry[:-n]
    x=np.tanh(x*.81)
    x*=min(.68/np.max(np.abs(x)),(.117 if loop else .145)/np.std(x))
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-f','f32le','-ac','1','-ar',str(RATE),
                    '-i','pipe:0','-c:a','libvorbis','-q:a','5',str(OUT/(name+'.ogg'))],
                   input=x.astype('<f4').tobytes(),check=True)


def gear():
    t=timeline(.43)
    encode('gear_release',latch(t,540)+.68*latch(t-.026,840)+.33*bell(t-.018,988,.12)
           +.58*fall(t,180,920,.055)*env(t,.066,.01)+.51*air(t,320,2450)*env(t,.069,.008))
    t=timeline(1)
    phase=TAU*219*t+.68*tone(t,23)
    encode('gear_flight',(.36*np.sin(phase)+.12*np.sin(phase*3)+.24*air(t,420,2070))
           *(.73+.21*tone(t,23)+.06*tone(t,46)),True)
    t=timeline(.53)
    encode('gear_hit',1.18*fall(t,322,88,.021)*env(t,.067)+.66*air(t,125,2450)*env(t,.035)
           +.54*bell(t,494,.145)+.41*latch(t-.054,1170)+.21*latch(t-.097,887)+.16*bell(t-.083,1479,.09))


def fan():
    t=timeline(.56)
    encode('fan_open',latch(t,263)+.57*fall(t,64,221,.136)*env(t,.174,.034)
           +.81*air(t,99,1150)*env(t,.135,.02)+.31*bell(t,330,.127))
    t=timeline(2)
    wobble=.12*tone(t,1.5)+.09*tone(t,12)+.04*tone(t,24)
    encode('fan_flow',(.36*air(t,94,740)+.1*air(t,1010,3060)+.26*tone(t,82.5)+.14*tone(t,165)
           +.068*np.sin(TAU*247.5*t+.5*tone(t,1)))*(.72+wobble),True)
    t=timeline(.38)
    encode('fan_heat',(.73*air(t,142,1310)+.34*fall(t,138,70,.059))*env(t,.094,.022)
           +.15*air(t-.04,1300,3550)*env(t-.04,.064))
    t=timeline(.46)
    encode('fan_reverse',.67*air(t,370,2300)*np.exp(-((t-.118)/.069)**2)
           +.55*fall(t,610,138,.088)*env(t,.148,.029)+latch(t-.105,237))
    t=timeline(.67)
    encode('fan_close',.55*fall(t,189,51,.155)*env(t,.184)+.35*air(t,100,2020)*env(t,.164)
           +.42*latch(t-.182,284)+.24*bell(t-.18,330,.091))


def press():
    t=timeline(1)
    teeth=(.5+.5*tone(t,8))**9
    encode('press_wind',.22*tone(t,110)+.17*tone(t,165)+.09*tone(t,440)+.1*air(t,149,814)
           +teeth*(.21*air(t,390,2600)+.21*tone(t,685)),True)
    t=timeline(.47)
    encode('press_release',latch(t,233)+.7*latch(t-.053,348)+.46*bell(t,440,.163)
           +.48*air(t,118,1180)*env(t-.081,.122,.048)+.49*fall(t,315,63,.158)*env(t,.21,.031))
    t=timeline(.68)
    encode('press_hit',1.4*fall(t,183,47,.035)*env(t,.126)+.79*air(t,70,380)*env(t,.102)
           +.61*air(t,510,2780)*env(t,.032)+.69*bell(t,165,.16)+.24*bell(t,554,.126)
           +.55*latch(t-.073,271)+.33*air(t,138,720)*env(t-.065,.16,.021))


def workshop():
    # One second loops. Whole cycles for both the shaft and tooth frequencies.
    t=timeline(1)
    sweep=.5+.5*tone(t,19)
    encode('saw_spin',(.15*np.sin(TAU*364*t+.57*tone(t,19))+.08*tone(t,728)
           +.32*air(t,480,2450))*(.57+.32*sweep)+.05*air(t,220,560),True)
    encode('drill_turn',(.31*tone(t,97)+.16*np.sin(TAU*291*t+1.1*tone(t,11))
           +.28*air(t,164,810))*(.65+.3*tone(t,11)+.05*tone(t,33)),True)
    hubs=(.5+.5*tone(t,4))**5
    encode('mill_roll',(.48*air(t,57,380)+.29*tone(t,69)+.2*tone(t,138))*(.44+.5*hubs)
           +.12*air(t,481,1530)*hubs,True)
    teeth=(.5+.5*tone(t,6))**14
    encode('ratchet',.16*tone(t,132)+.07*tone(t,264)+.15*air(t,145,661)
           +(.4*air(t,400,2100)+.34*tone(t,532))*teeth,True)
    t=timeline(.31)
    encode('saw_bite',.65*air(t,350,3300)*env(t,.062)*(.8+.35*tone(t,33))
           +.56*fall(t,730,216,.045)*env(t,.064)+.42*latch(t-.042,365))
    t=timeline(.59)
    encode('stoke',.86*air(t,94,653)*env(t,.132,.034)+.41*air(t,852,3320)*env(t-.047,.13,.04)
           +.39*fall(t,64,253,.06)*env(t,.077,.01)+.21*bell(t,483,.117))
    encode('spring',latch(t,266)+.69*fall(t,111,691,.106)*env(t,.119,.013)
           +.38*bell(t-.042,345,.144)+.48*air(t,283,1735)*env(t,.101,.04))
    encode('piston_air',.65*fall(t,191,62,.042)*env(t,.12)+.78*air(t,145,1756)*env(t,.092,.009)
           +.45*latch(t-.081,190)+.27*air(t,601,2878)*env(t-.13,.086,.025))
    encode('claw_snap',latch(t,371)+.66*latch(t-.025,447)+.41*bell(t,698,.087)
           +.36*fall(t,265,76,.013)*env(t,.071))
    t=timeline(.83)
    encode('plate_lock',sum(g*latch(t-s,hz) for g,s,hz in
           [(1,0,235),(.8,.071,411),(.78,.158,319),(1,.302,177)])
           +.47*bell(t-.302,363,.151)+.39*air(t,212,818)*env(t,.185,.028))
    encode('arm_servo',.48*fall(t,180,446,.094)*env(t,.138,.034)+.46*air(t,255,1334)*env(t,.114,.045)
           +.47*latch(t,388)+.84*latch(t-.205,238)+.37*bell(t-.22,523,.119))
    t=timeline(1.08)
    encode('master_start',.48*air(t,103,660)*env(t,.199,.013)
           +sum(.34*bell(t-i*.073,hz,.228)+.57*latch(t-i*.073,hz*.66)
                for i,hz in enumerate((165,247.5,330,412.5,495,660)))
           +.51*fall(t,146,51,.102)*env(t-.365,.157))


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    import sys
    if '--workshop-only' not in sys.argv:
        gear()
        fan()
        press()
    global RNG
    RNG=np.random.default_rng(71458)
    workshop()
    events={key:{'subtitle':'subtitles.create_spellbook.'+key,'sounds':['create_spellbook:spell/'+key]} for key in LABELS}
    (ASSETS/'sounds.json').write_text(json.dumps(events,indent=2)+'\n',encoding='utf8')
    for column,lang in enumerate(('zh_cn','en_us')):
        path=ASSETS/'lang'/(lang+'.json')
        strings=json.loads(path.read_text(encoding='utf8'))
        strings.update({'subtitles.create_spellbook.'+k:v[column] for k,v in LABELS.items()})
        path.write_text(json.dumps(strings,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
