"""Verify the edit against all 240 submitted PNGs. Does not modify any asset."""
from pathlib import Path
import subprocess as sp, wave, sys, json, hashlib, os, platform, csv
import numpy as np
import cv2
os.chdir(Path(__file__).resolve().parents[1])
print(platform.platform(),sys.version.split()[0],'numpy',np.__version__,'OpenCV',cv2.__version__)
print(sp.check_output(['ffmpeg','-version'],text=True).splitlines()[0])
main='07_output/First_Play.mp4'
def media(path,w,h):
    cmd=['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_frames,sample_rate,channels,duration','-of','json',path]
    print(sp.list2cmdline(cmd))
    result=sp.check_output(cmd,text=True)
    print(result.strip())
    v,a=json.loads(result)['streams']
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))==(w,h,'24/1',240)
    assert (a['sample_rate'],a['channels'])==('48000',2)
    assert all(abs(float(st['duration'])-10)<.001 for st in (v,a))
    sp.run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'],check=True)
media(main,1280,720)
media('08_preview/S01_proxy.mp4',640,360)
def wav(name):
    with wave.open('06_audio/'+name+'.wav','rb') as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes())==(48000,2,2,480000)
        return np.frombuffer(w.readframes(480000),dtype='<i2').reshape(-1,2).astype(np.int32)
score,fx,mix=map(wav,['Motif','Mechanism','First_Play'])
assert np.max(np.abs(mix-score-fx))<=1 and np.abs(mix).max()<32767
on=np.where(score[:,0]!=0)[0]
assert 113*2000<=on.min()<114*2000 and on.max()<229*2000
dec=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',main,'-map','0:a:0','-f','s16le','-']),dtype='<i2').reshape(-1,2)
corr=np.corrcoef(dec[:480000,0],mix[:,0])[0,1]
print('AUDIO_OK stereo PCM 48k, samples',len(mix),'motif range',on.min(),on.max(),'AAC left correlation',round(corr,6))
assert corr>.97
seq=sorted(Path('04_render/S01').glob('*.png'))
assert [p.name for p in seq]==[f'S01_{i:04d}.png' for i in range(1,241)]
cmd=['ffmpeg','-v','error','-xerror','-i',main,'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24','-f','rawvideo','-']
errors=[]
seen=set()
with sp.Popen(cmd,stdout=sp.PIPE) as p:
    for i,src in enumerate(seq):
        data=src.read_bytes()
        seen.add(hashlib.sha256(data).digest())
        frame=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_UNCHANGED)
        assert frame.shape==(720,1280,3) and frame.dtype==np.uint16,src
        assert frame.max()-frame.min()>16000,src
        rgb=cv2.convertScaleAbs(frame,alpha=1/257)
        actual=np.frombuffer(p.stdout.read(rgb.size),np.uint8).reshape(rgb.shape)
        errors.append(float(np.mean(cv2.absdiff(rgb,actual))))
    assert not p.stdout.read(1) and p.wait()==0
print('FRAMES_OK 240 RGB16 PNGs, distinct',len(seen),'mean absolute error RGB8',round(np.mean(errors),4),'max frame MAE',round(max(errors),4),'at',int(np.argmax(errors))+1)
assert max(errors)<5 and len(seen)>=235
for path in Path('08_preview').glob('*.png'):
    im=cv2.imdecode(np.frombuffer(path.read_bytes(),np.uint8),cv2.IMREAD_COLOR)
    assert im.shape[:2]==((360,1920) if 'contact' in path.name else (720,2560)),path
assert len(list(Path('08_preview').glob('check_*.png')))==6
assert Path('08_preview/S01_contact.png').is_file()
assert not list(Path('.').rglob('*.blend1'))
if Path('SHA256SUMS').exists():
    lines=Path('SHA256SUMS').read_text(encoding='utf8').splitlines()
    files={p.as_posix() for p in Path('.').rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
    assert set(line[66:] for line in lines)==files
    for line in lines:
        assert hashlib.sha256(Path(line[66:]).read_bytes()).hexdigest()==line[:64],line[66:]
    print('HASHES_OK',len(lines))
print('VERIFIED edit, proof sheets, audio and image sequence')
