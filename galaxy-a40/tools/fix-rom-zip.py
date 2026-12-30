# Replaces ONLY the installer program (update-binary) of a ROM with the one from another ROM.
# Useful when the original one crashes under the old TWRP kernel (signal 6, MADV_WIPEONFORK).
# The content of the ROM is not modified: every file is copied, then checked.
# usage: fix-rom-zip.py rom.zip installer output.zip
#   installer = an update-binary file, or another ROM (.zip) to take it from
import sys, zipfile, shutil
UB = 'META-INF/com/google/android/update-binary'
rom, preteur, sortie = sys.argv[1:4]
binaire = zipfile.ZipFile(preteur).read(UB) if zipfile.is_zipfile(preteur) else open(preteur, 'rb').read()
assert binaire[:4] == b'\x7fELF', 'this file is not a program'
assert b'MADV_WIPEONFORK' not in binaire, 'this installer would have the same problem'
with zipfile.ZipFile(rom) as a, zipfile.ZipFile(sortie, 'w', allowZip64=False) as b:
    for i in a.infolist():
        n = zipfile.ZipInfo(i.filename, i.date_time)
        n.compress_type, n.external_attr, n.create_system = i.compress_type, i.external_attr, i.create_system
        if i.filename == UB:
            b.writestr(n, binaire)
        elif i.is_dir():
            b.writestr(n, b'')
        else:
            n.file_size = i.file_size
            with a.open(i) as x, b.open(n, 'w') as y:
                shutil.copyfileobj(x, y, 8 << 20)
with zipfile.ZipFile(rom) as a, zipfile.ZipFile(sortie) as b:
    ca, cb = ({i.filename: (i.CRC, i.file_size, i.compress_type) for i in z.infolist()} for z in (a, b))
    diff = [k for k in ca if ca[k] != cb.get(k)] + [k for k in cb if k not in ca]
print('files:', len(cb), '| different from the original:', diff)
assert diff == [UB]
