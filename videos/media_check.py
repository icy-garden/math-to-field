"""Decode every picture and sound packet. Run with PyAV and numpy after production."""
import importlib

import av
import numpy as np
from playlist import HERE, read_manifest

def check_scripts(rows):
    by_id={row['id']:row for row in rows}
    seen=set()
    for name in ('bikes','positions','rotors','decisions','shorts'):
        mod=importlib.import_module(name)
        for key,(title,steps,_) in mod.EPISODES.items():
            assert key not in seen, key
            seen.add(key)
            row=by_id[key]
            assert (title,mod.BEATS[key])==(row['title'],row['beats']), key
            assert [s[1] for s in steps]==[line[1] for line in row['lines']], key
            for start,end,rect in getattr(mod,'HIDE',{}).get(key,[]):
                assert 1<=start<=end<=len(steps) and min(rect[2:])>0, (key,rect)
    assert seen==set(by_id), seen.symmetric_difference(by_id)


def test(row):
    with av.open(str(HERE/"mp4"/(row["id"]+".mp4"))) as media:
        v=media.streams.video[0]
        a=media.streams.audio[0]
        assert v.codec_context.name=="h264" and a.codec_context.name=="aac"
        assert (v.width,v.height)==(1280,720)
        times={}
        voiced=0
        counts={"audio":0,"video":0}
        v.thread_type="AUTO"
        for packet in media.demux(v,a):
            typ=packet.stream.type
            for frame in packet.decode():
                assert frame.time>times.get(typ,-1), (row["id"],typ)
                times[typ]=frame.time
                counts[typ]+=1
                if typ=="audio":
                    pcm=frame.to_ndarray()
                    assert np.isfinite(pcm).all()
                    voiced+=int(abs(pcm).max()>.02)
        assert counts["video"]>=len(row["lines"]) and voiced>counts["audio"]*.25
        assert all(abs(times[key]-row["seconds"])<.08 for key in counts),times
        return counts["video"]

if __name__=="__main__":
    rows=read_manifest()
    check_scripts(rows)
    print("Decoded",sum(test(row) for row in rows),"video frames and verified audio in",len(rows),"episodes.")
