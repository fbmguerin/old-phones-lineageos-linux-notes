# rebuilds a partition image from a ROM (new.dat.br), to read its files with debugfs
# usage: extract-partition.py rom.zip vendor output.img size-in-MB   (vendor: 656, system: 4920)
import zipfile, brotli, sys
z = zipfile.ZipFile(sys.argv[1]); p = sys.argv[2]
d = brotli.Decompressor(); f = z.open(p + '.new.dat.br'); tampon = bytearray()
def lit(n):
    while len(tampon) < n:
        b = f.read(1 << 20); assert b, 'unexpected end'
        tampon.extend(d.process(b))
    r = bytes(tampon[:n]); del tampon[:n]; return r
with open(sys.argv[3], 'wb') as s:
    s.truncate(int(sys.argv[4]) << 20)
    for l in z.read(p + '.transfer.list').decode().split('\n')[4:]:
        if not l.startswith('new '): continue
        r = list(map(int, l.split(' ')[1].split(',')))[1:]
        for a, b in zip(r[::2], r[1::2]):
            s.seek(a * 4096)
            for i in range(a, b, 256): s.write(lit(min(256, b - i) * 4096))
