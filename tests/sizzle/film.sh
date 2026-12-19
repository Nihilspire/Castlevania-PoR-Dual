#!/bin/bash
# film.sh STEP [K...]: STEP = game | boss | run | panel | menu | compose | all, for the given clips (default: every clip in
# clips.py), seven at a time. Work in ~/por-work/reel (game art: frames stay in WSL), or WORK= another folder
# (the second takes: SIZZLE_SET=more WORK=~/por-work/reel-more). See README.md.
# menu (the launcher / pause menu page) runs after every clip's game: its save slots' pictures come from them.
# boss (0.39's GIF) runs after the game and before the panel: both read its boss.json; clips without `boss` skip it.
# run (0.59's GIFs) too, for the panel: the RUN page's run.json; clips without `kept` skip it.
cd "$(dirname "$0")"
step=$1; shift
WORK=${WORK:-$HOME/por-work/reel}
ks=${*:-$(python3 -c 'import clips; print(" ".join(c["k"] for c in clips.CLIPS))')}
run() {
  printf '%s\n' $ks | xargs -P 7 -I{} sh -c "python3 $1.py {} $WORK > $WORK/$1_{}.out 2>&1"
  for k in $ks; do echo "== $1 $k"; tail -3 $WORK/$1_$k.out; done
}
mkdir -p $WORK
case $step in
  game|panel|menu|compose) run $step ;;
  boss) run bossfilm ;;
  run) run runfilm ;;
  all) run game; run bossfilm; run runfilm; run panel; run menu; run compose ;;
esac
