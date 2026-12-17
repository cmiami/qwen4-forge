import ctypes,sys,os,json,unittest,resource
lib=ctypes.CDLL('/usr/lib/libsandbox.dylib')
err=ctypes.c_char_p()
profile='(version 1)(deny default)(allow file-read* (subpath '+json.dumps(os.getcwd())+') (subpath '+json.dumps(sys.base_prefix)+') (subpath "/System") (subpath "/usr/lib"))(allow sysctl-read)'
resource.setrlimit(resource.RLIMIT_CPU,(12,12))
if lib.sandbox_init(profile.encode(),0,ctypes.byref(err)): raise RuntimeError(err.value)
sys.path.insert(0,os.getcwd())
suite=unittest.defaultTestLoader.discover('.',pattern=sys.argv[1])
r=unittest.TextTestRunner().run(suite)
sys.exit(0 if r.wasSuccessful() and r.testsRun else 1)
