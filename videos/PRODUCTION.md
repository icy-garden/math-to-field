# 讲解视频制作说明

每段视频都能单独看。先让观众遇到一个具体问题，停下来猜一次，接着在画面里把例子算完。最后再说哪些条件一变，原来的办法就可能失效。模型、示意场景和真实数据回放要分清。旁白由本地模型生成，字幕已压入视频。发音和停顿需要试听。

## 播放与复核

普通阅读只需播放 MP4，或用浏览器打开本目录下的 [player.html](player.html)。页面中的视频、逐句定位和搜索都在本地工作。图解、字幕和视频分开存放，播放器按相对路径寻找 mp4 子目录。视频与字幕的文件名用研究目录名、附文的文件名或数学条目的编号。

在仓库根目录运行 `python -X utf8 verify.py` 即可检查视频目录、文件、字幕时长和链接，无需安装影音依赖。需要完整解码测试时，运行 `python -X utf8 videos/media_check.py`，需要 PyAV 和 NumPy。

## 更新或新增一集

- 研究课的分镜见 [单车](bikes.py)、[路灯与分书](decisions.py)、[方格与地砖](positions.py)、[转盘](rotors.py)。每句由小标题、旁白、场景和步骤组成。舞台为 1200 × 420，每个元素可按旁白时长的比例推迟显示。
- 看图短讲见 [基础](intro_math.py)、[示例](intro_examples.py)、[形状](intro_shapes.py)、[其他](intro_more.py)。每句指定原始图解中的强调区域，坐标使用 960 × 540 画幅，取中间的图形区。多看一步比堆一屏新名词更有用。
- 新课要把编号加入 [播放目录](playlist.py) 的对应分组。先渲染、试听，再更新清单。更改旁白时，重新检查标题、重点标记、字幕和口播时机。发布前保留上个版本已经通过的数值复核。

制作环境使用 Python 3.14、Pillow 12、PyAV 17、NumPy、sherpa-onnx 2.0.4 和带有 H.264、AAC 的 FFmpeg 8。字体默认使用 Windows 微软雅黑，其他环境可设置 MTF_FONT 和 MTF_BOLD。将 [MeloTTS 中英文模型包](https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-melo-tts-zh_en.tar.bz2) 解压到 .local 下，或把 MELO_MODEL 指向含 model.onnx、dict 和词典的目录。模型与临时语音不入库。合成有随机性，重做一集时应重新核对时长。

在根目录制作单集或一组的示例

~~~sh
python -X utf8 videos/picture.py bikes
python -X utf8 videos/film.py bikes
python -X utf8 videos/film.py positions:row-erasure
~~~

短讲还需 Node.js、playwright-core 和 Chrome。设好 CHROME_PATH 后，先从仓库本地的 SVG 生成画面，再渲染所选条目。省略冒号和编号会渲染全组。保持本机工作目录只包含当前版本的中间文件。

~~~sh
node videos/plates.cjs
python -X utf8 videos/film.py shorts:hex
python -X utf8 videos/playlist.py --refresh
python -X utf8 videos/media_check.py
python -X utf8 verify.py
~~~

清单只刷新有本地制作记录的条目，其余复用已发布的记录。在重新生成的播放器里检查开头、中间提问和结尾，并确认导出后断网也能观看。
