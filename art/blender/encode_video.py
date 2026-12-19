"""PNG sequence -> H.264 MP4 with Blender's sequencer.  usage: blender -b -P encode.py -- <frames_dir> <out.mp4> [fps]"""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
fps = int(argv[2]) if len(argv) > 2 else 24
files = sorted(f for f in os.listdir(src) if f.lower().endswith(".png"))
sc = bpy.context.scene
sc.sequence_editor_create()
seqs = sc.sequence_editor.strips if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences
st = seqs.new_image("frames", os.path.join(src, files[0]), 1, 1)
for f in files[1:]:
    st.elements.append(f)
img = bpy.data.images.load(os.path.join(src, files[0]))
sc.render.resolution_x, sc.render.resolution_y = img.size
sc.render.resolution_percentage = 100
sc.frame_start, sc.frame_end = 1, len(files)
sc.render.fps = fps
try:
    sc.render.image_settings.media_type = "VIDEO"
except Exception as e:
    print("media_type", e)
sc.render.image_settings.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"
sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"
sc.render.ffmpeg.ffmpeg_preset = "GOOD"
sc.render.use_sequencer = True
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("DONE", out, len(files), "frames")
