"""SC2 Melody backend: fixed firmware revision and verified gain-0 callback."""
import hashlib,json,math,os,pathlib,re,struct,subprocess,sys,time,zlib
import flash
import shutil
import preferences
import audio_setup
import tempfile
ROOT=pathlib.Path(getattr(sys,'_MEIPASS',pathlib.Path(__file__).parent))
STOCK_HASH='330473552911bdad34423b1ad462f470c9805a9ff8976c1b20540c127aed8156'
BASE=0x8000
# Max is 3 LU above the previous maximum; high retains the previous maximum.
VOLUME_LEVELS={'max':0,'high':-3,'medium':-6,'quiet':-9}

def volume_filter(volume):
 if volume not in VOLUME_LEVELS:raise UserError('Unknown volume level / Неизвестный уровень громкости.')
 if volume=='max':return 'loudnorm=I=-14:TP=-1:LRA=7'
 return f'loudnorm=I=-17:TP=-3:LRA=7,volume={VOLUME_LEVELS[volume]+3}dB'

class UserError(Exception):pass
class DeviceCompatibilityError(UserError):pass

def state_dir():
 p=pathlib.Path(os.environ.get('LOCALAPPDATA',str(pathlib.Path.home())))/'SC2Melody'
 p.mkdir(parents=True,exist_ok=True);return p

def recovery_path():
 return preferences.config_path().parent/'recovery'/'IBEX_FW_6ADFB8D0.fw'

def stock_candidates():
 candidates=[]
 configured=os.environ.get('SC2_STOCK_FIRMWARE') or preferences.load().get('stock')
 if configured:
  candidates.append(pathlib.Path(configured))
 try:
  import winreg
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as key:
   candidates.append(pathlib.Path(winreg.QueryValueEx(key,'SteamPath')[0])/'bin/hardwareupdater/IBEX_FW_6ADFB8D0.fw')
 except OSError:pass
 candidates.append(pathlib.Path(os.environ.get('ProgramFiles(x86)',r'C:\Program Files (x86)'))/'Steam/bin/hardwareupdater/IBEX_FW_6ADFB8D0.fw')
 return candidates

def verified_stock(path):
 data=path.read_bytes()
 if hashlib.sha256(data).hexdigest()!=STOCK_HASH:
  raise UserError('Stock firmware SHA256 mismatch / Контрольная сумма заводской прошивки не совпала.')
 flash.FirmwareImage.parse(path,data)
 return data

def stock():
 # This is a preserved Steam file, NOT a flash dump from the controller.
 # Re-read and verify the durable copy before every write, even after restart.
 backup=recovery_path()
 if backup.is_file():
  try:return verified_stock(backup)
  except (OSError,UserError,flash.ToolError):pass
 for source in stock_candidates():
  try:data=verified_stock(source)
  except (OSError,UserError,flash.ToolError):continue
  backup.parent.mkdir(parents=True,exist_ok=True)
  with tempfile.NamedTemporaryFile(dir=backup.parent,suffix='.tmp',delete=False) as f:
   temporary=pathlib.Path(f.name)
   try:
    f.write(data);f.flush();os.fsync(f.fileno())
   except BaseException:
    f.close();temporary.unlink(missing_ok=True);raise
  try:
   verified_stock(temporary)
   temporary.replace(backup)
  finally:temporary.unlink(missing_ok=True)
  return verified_stock(backup)
 raise UserError('Не найдена оригинальная IBEX_FW_6ADFB8D0.fw в Steam. Запись заблокирована. Выберите свой оригинальный файл в ⚙.\nSupported stock firmware not found in Steam. Writing is blocked. Select your own original file in ⚙.')

def callback_template():
 # Derive the callback from the hash-verified local firmware, then set gain 0.
 data=stock()
 code=bytearray(data[32+0x3b874-BASE:32+0x3b8bc-BASE])
 code[2]=0x10  # LDR device table: literal moved by four bytes.
 code[0x1a]=0x0b  # LDR descriptor: literal moved by four bytes.
 code[0x26:0x2a]=bytes.fromhex('002300bf00bf00bf')
 return bytes(code)

def ffmpeg():
 configured=os.environ.get('SC2_FFMPEG') or preferences.load().get('ffmpeg')
 candidates=[configured,audio_setup.executable(),shutil.which('ffmpeg'),pathlib.Path(sys.executable).parent/'ffmpeg.exe',ROOT/'ffmpeg.exe']
 for path in candidates:
  if path and pathlib.Path(path).is_file():return str(path)
 raise UserError('FFmpeg not found. Open Settings (⚙) and choose ffmpeg.exe. / Откройте настройки (⚙) и выберите ffmpeg.exe.')

def validate_ffmpeg(path):
 path=pathlib.Path(path)
 if not path.is_file() or path.name.lower()!='ffmpeg.exe':raise UserError('Choose ffmpeg.exe / Выберите ffmpeg.exe.')
 result=subprocess.run([str(path),'-hide_banner','-filters'],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=15)
 if result.returncode or b'loudnorm' not in result.stdout:raise UserError('This FFmpeg build does not provide loudnorm / В этой сборке FFmpeg нет loudnorm.')

def ensure_audio(progress):
 if os.environ.get('SC2_FFMPEG'):
  path=os.environ['SC2_FFMPEG'];validate_ffmpeg(path);return path
 try:
  path=ffmpeg();validate_ffmpeg(path);return path
 except (OSError,UserError,subprocess.SubprocessError):pass
 try:
  path=audio_setup.download(progress,validate_ffmpeg)
  values=preferences.load();values['ffmpeg']=path;preferences.save(values)
  return path
 except Exception as exc:
  raise UserError('Не удалось подготовить FFmpeg. Проверьте интернет и снова выберите мелодию, либо укажите ffmpeg.exe в ⚙.\nFFmpeg setup failed. Check your connection and select the audio again, or choose ffmpeg.exe in ⚙.\n'+str(exc)) from exc

def configure_dependencies(stock_path='',ffmpeg_path=''):
 values=preferences.load()
 if stock_path:
  path=pathlib.Path(stock_path);data=path.read_bytes()
  if hashlib.sha256(data).hexdigest()!=STOCK_HASH:raise UserError('Stock firmware SHA256 mismatch. Required: IBEX_FW_6ADFB8D0.fw / Нужна оригинальная прошивка IBEX_FW_6ADFB8D0.fw.')
  flash.FirmwareImage.parse(path,data);values['stock']=str(path.resolve())
 if ffmpeg_path:
  path=pathlib.Path(ffmpeg_path);validate_ffmpeg(path)
  values['ffmpeg']=str(path.resolve())
 preferences.save(values)

def duration(path):
 r=subprocess.run([ffmpeg(),'-hide_banner','-nostdin','-i',str(path)],capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=30)
 text=r.stderr.decode('utf-8',errors='replace')
 match=re.search(r'Duration: (\d+):(\d+):(\d+(?:\.\d+)?)',text)
 if not match:raise UserError('Не удалось определить длину файла. Попробуйте MP3, WAV или FLAC.')
 value=int(match[1])*3600+int(match[2])*60+float(match[3])
 if value<=0:raise UserError('В файле нет звука.')
 return value

def convert(path,start=0,length=None):
 # Decode at most 3.001 seconds: bounded memory and exact duration gate.
 if start<0 or (length is not None and not 0<length<=3):raise UserError('Выберите фрагмент длиной до 3 секунд.')
 args=[ffmpeg(),'-hide_banner','-loglevel','error','-nostdin','-ss',str(start),'-i',str(path),'-t',str(length if length is not None else 3.001),'-vn','-ac','1','-ar','8000','-af','volume=0.7','-c:a','pcm_mulaw','-f','mulaw','pipe:1']
 r=subprocess.run(args,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=45)
 if r.returncode:raise UserError('Не удалось прочитать аудиофайл. Выберите MP3, WAV, FLAC, M4A или OGG.')
 if not r.stdout:raise UserError('В файле нет звука.')
 if len(r.stdout)>24000:raise UserError('Мелодия длиннее 3 секунд. Сначала обрежьте файл до 3 секунд или меньше.')
 return r.stdout

def bl(at,target):
 v=(target-at-4)&0x1ffffff;s=v>>24;i1=(v>>23)&1;i2=(v>>22)&1
 return struct.pack('<HH',0xf000|(s<<10)|((v>>12)&0x3ff),0xd000|((~(i1^s)&1)<<13)|((~(i2^s)&1)<<11)|((v>>1)&0x7ff))

def build(samples):
 if not 1<=len(samples)<=24000:raise UserError('Допустимая длительность: от 0 до 3 секунд.')
 original=stock();d=bytearray(original[32:])
 def append(blob):
  while len(d)%4:d.append(0)
  a=BASE+len(d);d.extend(blob);return a
 sample_addr=append(samples)
 desc_addr=append(struct.pack('<IHBB',sample_addr,len(samples),8,0))
 callback=bytearray(callback_template())
 if len(callback)!=76 or callback[0x26:0x2e]!=bytes.fromhex('002300bf00bf00bf'):
  raise UserError('Шаблон обработчика повреждён.')
 callback_addr=(BASE+len(d)+3)&~3
 callback[0x16:0x1a]=bl(callback_addr+0x16,0x52a68)
 callback[0x3c:0x40]=bl(callback_addr+0x3c,0x50b7c)
 struct.pack_into('<I',callback,0x48,desc_addr)
 assert append(callback)==callback_addr
 sequence_addr=append(struct.pack('<H2xIH2xI',0,callback_addr|1,math.ceil(len(samples)/8)+25,0))
 struct.pack_into('<II',d,0x6f180-BASE,sequence_addr,sequence_addr)
 if BASE+len(d)>=0x78000:raise UserError('Мелодия не помещается в доступную область прошивки.')
 h=bytearray(original[:32]);struct.pack_into('<II',h,4,len(d),zlib.crc32(d));image=bytes(h)+d
 flash.FirmwareImage.parse(pathlib.Path('custom.fw'),image)
 return image

def check_device(info):
 if info.fw_class!='ibex' or info.hw_id!=74:
  raise UserError('Only Steam Controller (Ibex), hardware revision 74, is supported.')
 if not info.unit_serial or info.unit_serial=='None':
  raise UserError('Cannot identify controller serial number.')

def find_device():
 candidates=[]
 for port,kind in flash.list_bootloader_ports():
  if kind=='ibex':candidates.append(('boot',flash.query_boot_info(port,kind)))
 for d in flash.enumerate_hid_devices():
  if d.type_id==flash.TYPE_TRITON_USB:candidates.append(('usb',d))
 if len(candidates)>1:
  raise UserError('Connect only one Steam Controller by USB, then retry.')
 if not candidates:
  raise UserError('Connect the controller by USB and close Steam. Manual bootloader: hold View + Menu + A, press Steam, then connect USB.')
 mode,device=candidates[0]
 if mode=='boot':check_device(device)
 else:
  if device.hardware_id!=74 or device.current_ts!=0x6adfb8d0:
   raise DeviceCompatibilityError(f'Контроллер: ревизия {device.hardware_id}, прошивка {device.current_ts or 0:08X}. Эта сборка поддерживает только ревизию 74 / 6ADFB8D0.\nЗапись не начиналась, прошивка не изменена.\nThis build requires hardware 74 / firmware 6ADFB8D0. No firmware was written.')
  if not device.serial_number or device.serial_number=='None':
   raise UserError('Cannot identify controller serial number.')
 return mode,device

def connection_key():
 # Cheap presence check only. No mode changes, flash commands or audio playback.
 import hid
 usb=tuple(sorted(str(d['path']) for d in hid.enumerate(0x28de,0x1302)))
 boot=tuple(sorted(port for port,kind in flash.list_bootloader_ports() if kind=='ibex'))
 return usb,boot

def prepare_connected_recovery():
 find_device()  # Validate exactly one supported device; never reboot it here.
 stock()
 return recovery_path()

def boot_device(progress):
 mode,device=find_device()
 if mode=='usb':
  serial=device.serial_number
  progress(8,'Переключение контроллера в загрузчик…')
  flash.send_hid_reboot_to_bootloader(device)
  deadline=time.monotonic()+20
  while time.monotonic()<deadline:
   for port,kind in flash.list_bootloader_ports():
    if kind=='ibex':
     info=flash.query_boot_info(port,kind)
     if info.unit_serial==serial:check_device(info);return info
   time.sleep(.5)
  raise UserError('Bootloader did not appear for the selected controller. Use View + Menu + A, then Steam and USB.')
 return device

def permitted_header(header):
 known=[stock()[:32].hex()]
 if header.hex() in known:return True
 # Accept only images this app generated and retained, not arbitrary same-version firmware.
 for p in state_dir().glob('melody-*.fw'):
  try:
   data=p.read_bytes();flash.FirmwareImage.parse(p,data)
   if data[:32]==header and matches_baseline(data):return True
  except (OSError,flash.ToolError):pass
 return False

def matches_baseline(image):
 # Reject retained images for an older firmware, even when their headers match.
 original=stock()
 if len(image)<len(original):return False
 ranges=[(32+0x1d88e-BASE,32+0x1d88e-BASE+4),
         (32+0x6f180-BASE,32+0x6f180-BASE+8),
         (32+0x6f180-BASE+16,32+0x6f180-BASE+20)]
 start=32
 for left,right in sorted(ranges):
  if image[start:left]!=original[start:left]:return False
  start=right
 return image[start:len(original)]==original[start:]

def install(image,restore,progress,samples=None,target="startup",volume="max"):
 if not restore:volume_filter(volume)
 stock()  # Verify recovery image before rebooting or writing anything.
 progress(3,'Проверка файла и контроллера…')
 info=boot_device(progress)
 if not restore and not permitted_header(info.raw_response[4:36]):
  raise UserError('Установленная прошивка не распознана. Сначала восстановите штатную прошивку кнопкой в приложении.')
 p=state_dir();(p/'last-bootloader-info.json').write_text(json.dumps(flash.boot_info_to_json(info),indent=2))
 if restore:
  data=stock();path=p/'restore-stock.fw'
 else:
  if samples is not None:
   if target not in ('startup','shutdown'):raise UserError('Неизвестный тип мелодии.')
   progress(10,'Сохраняю вторую мелодию и выравниваю громкость…')
   pair=extract_pair(image_for_header(info.raw_response[4:36]));pair[target]=samples
   image=build_pair(**pair,volume=volume)
  data=image;path=p/('melody-'+hashlib.sha256(data).hexdigest()[:16]+'.fw')
 path.write_bytes(data)
 fw=flash.FirmwareImage.load(path,target='ibex')
 # Restrict logging override to this background operation; no other operations run concurrently.
 oldout=flash.out
 def update(*args,**kwargs):
  text=' '.join(map(str,args))
  if text.startswith('PROGRESS:'):
   value=int(text.split(':')[1].strip().strip('%'));progress(15+value*.8,f'Запись прошивки: {value}%')
  elif text=='ERASING':progress(12,'Подготовка памяти — не отключайте USB…')
  elif text=='RESETTING':progress(97,'Перезапуск контроллера…')
 try:
  flash.out=update;flash.flash_bootloader_port(info.port,fw)
 finally:flash.out=oldout
 progress(100,'Готово. Выключите и включите контроллер для проверки.')
# Pair editing: scripts 1/2 = startup, script 5 = shutdown.
# Both are normalized and stored as 4 kHz mu-law to fit two 3-second clips
# without expanding into the reserved upper flash area.
def balanced(samples,rate=8000,volume="max"):
 r=subprocess.run([ffmpeg(),'-hide_banner','-loglevel','error','-nostdin','-f','mulaw','-ar','8000','-ac','1','-i','pipe:0','-af',volume_filter(volume),'-ar',str(rate),'-ac','1','-c:a','pcm_mulaw','-f','mulaw','pipe:1'],input=samples,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=30)
 if r.returncode or not r.stdout:raise UserError('Не удалось выровнять громкость фрагмента.')
 return r.stdout[:rate*3]

def _ror(value,bits):return ((value>>bits)|(value<<(32-bits)))&0xffffffff

def _mov_r2(value):
 for imm in range(4096):
  if imm>>10==0:
   b=imm&255;kind=(imm>>8)&3
   expanded=[b,(b<<16)|b,(b<<24)|(b<<8),b*0x01010101][kind]
  else:expanded=_ror(128|(imm&127),imm>>7)
  if expanded==value:return struct.pack('<HH',0xf04f|((imm>>11)<<10),((imm>>8)&7)<<12|0x200|(imm&255))
 raise UserError('Не удалось задать задержку выключения.')

def build_pair(startup=None,shutdown=None,volume="max"):
 volume_filter(volume)
 original=stock();d=bytearray(original[32:])
 def append(blob):
  while len(d)%4:d.append(0)
  addr=BASE+len(d);d.extend(blob);return addr
 for kind,samples in [('startup',startup),('shutdown',shutdown)]:
  if samples is None:continue
  if not 0<len(samples)<=24000:raise UserError('Каждая мелодия должна быть не длиннее 3 секунд.')
  audio=balanced(samples,4000,volume=volume)
  sample_addr=append(audio);desc_addr=append(struct.pack('<IHBB',sample_addr,len(audio),9,0))
  callback=bytearray(callback_template());callback_addr=(BASE+len(d)+3)&~3
  callback[0x16:0x1a]=bl(callback_addr+0x16,0x52a68);callback[0x3c:0x40]=bl(callback_addr+0x3c,0x50b7c)
  struct.pack_into('<I',callback,0x48,desc_addr);assert append(callback)==callback_addr
  seq=append(struct.pack('<H2xIH2xI',0,callback_addr|1,math.ceil(len(audio)/4)+25,0))
  if kind=='startup':struct.pack_into('<II',d,0x6f180-BASE,seq,seq)
  else:
   struct.pack_into('<I',d,0x6f180-BASE+16,seq)
   # Ordinary power-off currently schedules shutdown after 0.5 seconds.
   # Keep its scheduling mechanism and allow the chosen clip plus a margin.
   at=0x1d88e-BASE
   if original[32+at:32+at+4]!=bytes.fromhex('4ff48042'):raise UserError('Неизвестная инструкция задержки выключения.')
   ticks=max(0x4000,math.ceil((len(audio)/4000+.15)*4)*8192)
   d[at:at+4]=_mov_r2(ticks)
 if BASE+len(d)>=0x78000:raise UserError('Две мелодии не помещаются в доступную память.')
 h=bytearray(original[:32]);struct.pack_into('<II',h,4,len(d),zlib.crc32(d));result=bytes(h)+d
 flash.FirmwareImage.parse(pathlib.Path('pair.fw'),result)
 return result

def image_for_header(header):
 if stock()[:32]==header:return stock()
 candidates=list(state_dir().glob('melody-*.fw'))
 for p in candidates:
  try:
   data=p.read_bytes();flash.FirmwareImage.parse(p,data)
   if data[:32]==header and matches_baseline(data):return data
  except (OSError,flash.ToolError):pass
 raise UserError('Не найден сохранённый образ текущей прошивки. Вторая мелодия не будет перезаписана. Верните штатную прошивку или используйте папку с историей этого приложения.')

def extract_pair(image):
 flash.FirmwareImage.parse(pathlib.Path('installed.fw'),image)
 original=stock()
 def read(addr,size):
  off=32+addr-BASE
  if off<32 or off+size>len(image):raise UserError('Повреждён адрес аудиофрагмента в сохранённом образе.')
  return image[off:off+size]
 result={}
 for kind,index in [('startup',0),('shutdown',4)]:
  table=32+0x6f180-BASE+index*4
  if image[table:table+4]==original[table:table+4]:result[kind]=None;continue
  seq=struct.unpack_from('<I',image,table)[0];callback=struct.unpack('<I',read(seq+4,4))[0]&~1
  # Recognize our 72-byte initial callback or the 76-byte gain-0 family.
  code=read(callback,72)
  extended=code[0x26:0x2e] in (bytes.fromhex('002300bf00bf00bf'),bytes.fromhex('94f93830033300bf'))
  desc=struct.unpack('<I',read(callback+(0x48 if extended else 0x44),4))[0]
  addr,count,mode,flags=struct.unpack('<IHBB',read(desc,8))
  if mode not in (8,9) or flags!=0:raise UserError('Неизвестный формат сохранённой мелодии.')
  audio=read(addr,count)
  if mode==9:
   r=subprocess.run([ffmpeg(),'-hide_banner','-loglevel','error','-f','mulaw','-ar','4000','-ac','1','-i','pipe:0','-ar','8000','-c:a','pcm_mulaw','-f','mulaw','pipe:1'],input=audio,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=30)
   if r.returncode:raise UserError('Не удалось прочитать вторую мелодию.')
   audio=r.stdout
  result[kind]=audio
 return result
