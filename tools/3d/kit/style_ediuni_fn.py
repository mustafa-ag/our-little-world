# uni in the Cartoon look: the same builder as Edinburgh Old Town (style_edioldtown_fn.py) with PLACE='uni'
# (data: style_ediuni_data.json, the city json after the game's prepare step). Plain Python:
#   EO_PLACE=uni python3 style_edioldtown_fn.py <out.glb> [W|E]   (or run this file: python3 style_ediuni_fn.py <out.glb> [W|E])
# Inside Blender: exec this file (it sets PLACE and runs the shared builder).
import os, sys
os.environ['EO_PLACE'] = 'uni'
_p = os.path.join(os.path.dirname(os.path.abspath(globals().get('__file__', sys.argv[0]))), 'style_edioldtown_fn.py')
g = dict(globals())
g['PLACE'] = 'uni'
g['__file__'] = _p
exec(compile(open(_p).read(), _p, 'exec'), g)
result = g.get('result')
