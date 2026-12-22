"""Rebuild the two edits and proof sheets from 16-bit RGB stills, without a GUI."""
from pathlib import Path
import subprocess as sp
import sys,os
os.chdir(Path(__file__).resolve().parents[1])
frames=Path('04_render/S01')
movie='07_output/First_Play.mp4'
preview='08_preview/S01_proxy.mp4'
pattern='04_render/S01/S01_%04d.png'
wav='06_audio/First_Play.wav'
def run(*args):
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-y',*args]
    print(sp.list2cmdline(cmd),flush=True)
    sp.run(cmd,check=True)
def edit(out,size,q):
    run('-framerate','24','-start_number','1','-i',pattern,'-i',wav,
        '-map','0:v:0','-map','1:a:0','-vf','scale='+size+':flags=lanczos:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v','libx264','-preset','medium','-threads','6','-crf',q,'-g','24','-color_range','tv',
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','192k' if q=='15' else '96k',
        '-ar','48000','-t','10','-movflags','+faststart',out)
def proofs():
    def frame(i):return str(frames/f'S01_{i:04d}.png')
    run('-i',frame(1),'-i',frame(120),'-i',frame(240),'-filter_complex',
        '[0:v][1:v][2:v]hstack=inputs=3,scale=1920:360:flags=lanczos,format=rgb24',
        '-frames:v','1','-update','1','08_preview/S01_contact.png')
    for i in [1,54,104,120,197,240]:
        run('-i',frame(i),'-i',movie,'-filter_complex',
            f'[0:v]format=rgb24[a];[1:v]select=eq(n\\,{i-1}),setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24[b];[a][b]hstack=inputs=2:shortest=1',
            '-frames:v','1','-update','1',f'08_preview/check_{i:04d}.png')
if __name__=='__main__':
    if sorted(p.name for p in frames.glob('*.png'))!=[f'S01_{n:04}.png' for n in range(1,241)]:
        sys.exit('Expected frames 0001 through 0240')
    edit(movie,'1280:720','15')
    edit(preview,'640:360','26')
    proofs()
    assert all(Path(f'08_preview/check_{i:04d}.png').is_file() for i in [1,54,104,120,197,240])
    print('EDIT_OK 240 frames, 24 fps, 10 s')
