"""Copy optional customer materials as-is, without replacing prior work."""
from pathlib import Path
import sys

def deliver(folder):
    target=Path(folder).resolve()
    target.mkdir(parents=True,exist_ok=True)
    for name in ('年会抽奖填写表.xlsx','选款手册.html'):
        raw=(Path(__file__).resolve().parents[1]/'assets'/name).read_bytes()
        for i in range(1,10001):
            result=target/(name if i==1 else f'{Path(name).stem}-{i}{Path(name).suffix}')
            try:
                with result.open('xb') as f:f.write(raw)
            except FileExistsError:
                if result.is_symlink() or not result.is_file() or result.stat().st_size!=len(raw) or result.read_bytes()!=raw:continue
            print(result)
            break
        else:raise FileExistsError(name)
if __name__=='__main__':deliver(sys.argv[1])
