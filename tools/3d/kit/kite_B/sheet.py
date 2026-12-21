import sys,glob,subprocess,os
o=sys.argv[1];fs=sorted(f for f in glob.glob(o+'/*.jpg') if not f.endswith('_sheet.jpg'))
s=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sheet_bl.py');P=os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/')
subprocess.run([P+'tools/agent_test/bl.sh','-',s,o+'/_sheet.jpg',*fs],capture_output=True)
