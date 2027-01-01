import struct,hashlib
from nbt import decode,canonical_bytes
def u(s):
 b=s.encode('utf-8');return struct.pack('<H',len(b))+b
def tag(t,n,b):return bytes([t])+u(n)+b
def root(x,z,extra=(),reverse=False):
 fields=[tag(8,'id',u('Chest')),tag(3,'x',struct.pack('<i',x)),tag(3,'y',struct.pack('<i',65)),tag(3,'z',struct.pack('<i',z)),*extra]
 if reverse:fields.reverse()
 return b'\x0a'+u('')+b''.join(fields)+b'\x00'
def c(b):return canonical_bytes('present',decode(b,0,0)[0])
a=root(0,0,[tag(1,'Byte',b'\x01'),tag(2,'Short',struct.pack('<h',4)),tag(9,'Items',b'\x01'+struct.pack('<i',2)+b'\x01\x02')])
b=root(1,0,[tag(5,'Float',bytes.fromhex('00000080'))])
assert c(a+b)==c(b+root(0,0,[tag(1,'Byte',b'\x01'),tag(2,'Short',struct.pack('<h',4)),tag(9,'Items',b'\x01'+struct.pack('<i',2)+b'\x01\x02')],True))
assert c(a)!=c(root(0,0,[tag(3,'Byte',struct.pack('<i',1)),tag(2,'Short',struct.pack('<h',4)),tag(9,'Items',b'\x01'+struct.pack('<i',2)+b'\x01\x02')]))
assert c(a)!=c(root(0,0,[tag(1,'Byte',b'\x01'),tag(2,'Short',struct.pack('<h',4)),tag(9,'Items',b'\x01'+struct.pack('<i',2)+b'\x02\x01')]))
assert c(root(0,0,[tag(5,'f',bytes.fromhex('00000000'))]))!=c(root(0,0,[tag(5,'f',bytes.fromhex('00000080'))]))
assert c(root(0,0,[tag(9,'empty',b'\x01'+struct.pack('<i',0))]))!=c(root(0,0,[tag(9,'empty',b'\x02'+struct.pack('<i',0))]))
for bad in (a+a,root(0,0,[tag(3,'x',struct.pack('<i',0))]),root(16,0),root(0,0,[tag(13,'unknown',b'')]),a[:-1]):
 try:decode(bad,0,0)
 except (ValueError,UnicodeDecodeError):pass
 else:raise AssertionError('malformed NBT accepted')
assert canonical_bytes('absent',[])!=canonical_bytes('present',[])
print('P121_STAGE714_NBT_CONTRACT type widths, list order, IEEE bits, duplicate rejection, entity/compound order and absent-vs-empty')
