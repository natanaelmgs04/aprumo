import bpy,os,numpy
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print('OK',bpy.app.version_string,numpy.__version__)
bpy.ops.extensions.package_install_files(filepath=os.path.join(os.environ.get('APRUMO_BLENDER',os.path.join(R,'.blender')),'mpfb.zip'),repo='user_default',enable_on_install=True)
bpy.ops.wm.save_userpref()
print([k for k in bpy.context.preferences.addons.keys()])
print([o for o in dir(bpy.ops.mpfb)][:200])
