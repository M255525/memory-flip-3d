# 把 blender/models.glb 包成 models.js（base64），這樣直接點兩下 index.html 也能載入模型
import base64, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); b = base64.b64encode(open(R+'/blender/models.glb', 'rb').read()).decode()
open(R+'/models.js', 'w').write('/* 由 tools/pack.py 從 blender/models.glb 產生，不要手改 */\nwindow.MODELS_B64="'+b+'";\n')
