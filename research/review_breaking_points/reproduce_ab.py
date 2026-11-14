"""Rerun A/B in a NEW output directory without overwriting recorded evidence."""
import argparse
from pathlib import Path
from . import experiments_ab, duration_tail, abundance_control, rank_noise, verify_ab


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--main-only',action='store_true')
    args=parser.parse_args()
    destination=args.out.resolve()
    if destination.exists():raise SystemExit('choose a nonexistent output directory; existing evidence is preserved')
    experiments_ab.OUT=destination
    experiments_ab.pilot();experiments_ab.freeze();experiments_ab.confirm();experiments_ab.analyze()
    if not args.main_only:
        duration_tail.OUT=destination;duration_tail.DEST=destination/'duration_tail'
        duration_tail.pilot();duration_tail.freeze();duration_tail.confirm();duration_tail.analyze()
        abundance_control.OUT=destination;abundance_control.main()
        rank_noise.OUT=destination;rank_noise.main()
    verify_ab.OUT=destination;verify_ab.main()


if __name__=='__main__':main()
