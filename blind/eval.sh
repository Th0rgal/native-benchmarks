#!/bin/bash
# Runs the blind evaluation on one machine (lean.ci x86-64, or the DGX Spark). Written by the custodian on 1 January 2027, after the packing.
# It prints only counts and exit codes. Names of programs, messages and results stay in $W/private and $W/nb/build, where the runner also writes the sources.
# Do not open or list these two folders (so no ls -R, du or find in $W or $W/nb either), nor the processes during a run.
# usage: bash blind-eval.sh keygen | tools | lanes | preflight | unpack FILE.age | run "REASON" [small] | again FILE.age | status | save | restore FILE.age
# W is the work folder; on a replacement machine it must have the same path. Everything in $W/outbox may be copied; what is secret there is encrypted for the custodian.
set -euo pipefail; umask 077; export LC_ALL=C
W=${BLIND_EVAL:-$HOME/blind-eval}; PRIV=$W/private; OUT=$W/outbox; T=$W/tools; NB=$W/nb; RES=$PRIV/result.json; A=$(uname -m)
ME=$(realpath "${BASH_SOURCE[0]}"); mkdir -p "$PRIV" "$OUT" "$T" "$W/lanes" "$W/logs"
NB_COMMIT=e882105531b353421e8911e89e801312ff14c048
SUITE_SHA=6e47d6b8d9e63843d3d5ba6da1d3a42b02653afc07c2674e3a9ae93ab2489bdb
CUSTODIAN=age1pq1a435al9fzuydf8tnrx9mr44y2efvzfxp2z30xsxfqkv23cy80fumyzj6ydje3ndhq346d7y7pyu6f5u4x35sc8l2pfh79qpj8u3usk5zzgpv9ywcffjumsyu6upnk84cqdh7qly7zlzehxnfxz44f9m23wz3rqc8fjegz56t8y92ngwr22dq30ajjw2n5pjp4dxq5sg40jaajnvnk2yd2amq6vssuacn89t28g3hpf2zse5m732mfk92n3dgds27v2y6kkxr7a5fn98zg80x4z2r4ya30hye56arxzzxpm4chsmxr3mfs2flpyj5wyweh9kexkv96u5mg3d69mshpj76h4kck4vnljpgr64c90krrz6p3w5akyek6f8h6uueayasewrf43sjh8a5lyz2aac9vt4m7gt5rww90g5rtjv8mpdhu6eg0zxh5jhz09c6as0vheyltyxfry4x44xhg0u0jvqwvgs60q9kheqmyxgax8s7w6444avjg96scg48nkpkhpg3sgn547grgmu2p6lr5m5a0wucq2uq27vps2444rc5g2e4qyrqqp5llw39fv6nw2sv3pt5jjl5nyda9vzplyjt03a6g2vqp0c86dug0pezh54xnah6snnm0pvec6fkwx48tr923c0rj38qj0nw5qwztd5qlp4faupxczrj4rhcjhzhdv2dhm24guns5rnugacr3sraw42r6m3jdy3gkl05qvahsv3w2899gk9k0ch6c4f4ny75kl9yrcgcrger9ssxvmwp30tnj5g4k693yeg645tc9h6xfv3pujm5w2x043n9734qtufajv70wpjprnynl8w26cxgt76l3z7ef0ycwky9sedr0up42tncq489ejtcm6s9keu6xjwv3hl6npugpfx856cw44zjvxm62ax73v0qwv4fdujgw8dm362kph3vgxevlgt2ztrfrzgfefcr9mrzj92tk2q4995xgc6nfzzptccyxagxfy4tv9ctwxp2x2ekjxxr8nx52jzrp7m656m87algpsdlxxr7f2wf69s3hegnw5empxnwt2yw9tyxufrdwzjylv62zmdyrw4slx7xw76hrt4kgyfpvkqlquuejqa8f6xr5pnkyks5wld9vn6vx42f6ux8agypxdfxkk9n2jqm7z3alw670xy6kazzkchkx7q80qay3ssmestrqpqh9yauq0yzpr9dwjgaamygvwlcv3y8qtsagcwnuzwrlaah4k3er4xw9tdvffljsvq0saxgy2zs8ta49ryrn3rg6u98vfmqn27sjw3ggdtgzswzusc0fgdjtuycdk6mn9ddej4hnnyupvdnf22vd0v0pja9xgfwxg4kmpynlhv3g6dhv8f9mg90yry6857gmtf2ew8j2zdp0q558qvlqt9vej89xfxzws3c7qjelw66p66crm3fdldtwudg5myzxq5xqktczsncn78p9gjs27xxp2n8yzn37t3zgq5uxakf3jm0vvzsl3pj03mhpu5a0gua690mg4q2f2e2z6cnqaa93zpy7escxajxkh3693sfvsn94shkhx3qkj56rq6t4x6jptqk5xwea3dex57wnfs68ut9sljkxtxpzs2mgs5t8lkgg7j3nnyue8acdda6a3rdzf5kcw489u9yhs8jqqam8cjpe2t354puy5wcjesyyat2s7g2chp8mny63tdkxxrsx3z2nkmz4rmp37s3cpzdzumf5e40mty2k09z34my8texsvr2asfhxfenv2235ms88ae7fd6jwxrt4q2wycv4v3nr28kkx76tx7f78ks9y3u30t3kt4llz5se2uz23m4dvckn9hut9tmar7fvym70p42qas8908yd42s82skphvfvqx5dx497ge6z2mvunw3fjjzxr6n2u2fswvr3qlfpgsyc0ctuct0wps6smn0u
GH=https://github.com
case $A in
x86_64) AGE=(age-v1.4.0-linux-amd64.tar.gz 63d2f666efd5456eff86c956449ecb322f2b6eb6c5a5af4714ebb318650867cd)
    LEAN=(lean-4.37.1-linux.tar.zst dd354d8f12414de3ca9c53290c70c38f4272bd6d6c9b659da24fd3438873bea1);;
aarch64) AGE=(age-v1.4.0-linux-arm64.tar.gz 2d6f8a8c3eb30f365103993601a71fce71e57eeccf6a4c43c42192f899eab436)
    LEAN=(lean-4.37.1-linux_aarch64.tar.zst 58a922df91f3ffb084639f0cacc2cf370716c520a41d26c2a4da7e22fc31078f);;
*) echo "not one of the two machines" >&2; exit 1;;
esac
get() { # URL, SHA-256, program that must exist below tools/
    [ ! -x "$T/$3" ] || return 0; local f=$T/${1##*/}
    curl -fsSL --retry 5 -o "$f" "$1"; echo "$2  $f" | sha256sum --quiet -c -; mkdir -p "$T/${3%%/*}"
    case $f in *.zst) zstd -dc --long=30 "$f";; *.xz) xz -dc "$f";; *) gzip -dc "$f";; esac | tar -xf - -C "$T/${3%%/*}" --strip-components=1
    [ -x "$T/$3" ]; rm "$f"; }
environment() {
    local v; for v in $(compgen -e); do case $v in LEAN_NATIVE_*|ONLY|TARGET_CPU|PUBLISH|NO_RATTLE|ACCEPT|RETRIES|BUILD|JOBS|MAX_OTHER_CORES|*_LIMIT|QUIET_WAIT|CLANG|PYTHON*) unset "$v";; esac; done
    export LEAN_TOOLCHAIN=$T/lean LANES_DIR=$W/lanes PATH=$T/lean/bin:$T/age:$T/strace/usr/bin:$PATH SANDBOXED_ALLOW_RAW_LAKE=1 LEAN_NATIVE_TELEMETRY=off PYTHONDONTWRITEBYTECODE=1
    # lean.ci: the LLVM project's 23.1.5, as in runner/setup_lean_ci.sh and the rehearsal. DGX Spark: CLANG stays unset, so the runner takes 23.1.5 from nixpkgs.
    [ "$A" != x86_64 ] || export CLANG=$T/llvm/bin/clang; }
pack() { zstd -q -T0 -10 --long=27 | "$T/age/age" -R <(echo "$CUSTODIAN") -o "$OUT/.$1.$$" && mv "$OUT/.$1.$$" "$OUT/$1"; } # stdin, name
binaries() { # once after each build: the built programs, without which nobody can go on on another machine
    local h; h=$(python3 -I -c 'import hashlib,json,sys; print(hashlib.sha256(json.dumps(json.load(open(sys.argv[1]))["built"],sort_keys=True).encode()).hexdigest()[:12])' "$RES")
    [ -e "$OUT/binaries-$A-$h.tar.zst.age" ] || tar -cf - -C "$W" --exclude='*.d/kept' --exclude='*.d/tmp' nb/build/blind private/result.json | pack "binaries-$A-$h.tar.zst.age"; }
latest() { [ -e "$RES" ] || return 0; (cd "$NB"; python3 blind/cells.py "$RES") > "$PRIV/cells.txt" 2>&1 || true
    tar -cf - -C "$W" --warning=no-file-changed private/result.json private/cells.txt private/run.log outbox/starts.txt | pack "latest-$A.tar.zst.age"; }
log_start() { echo "$(date -u +%FT%TZ) | boot $(cut -c1-8 /proc/sys/kernel/random/boot_id) | $1" >> "$OUT/starts.txt"; }
free() { ! flock -n "$W/lock" true || return 0; echo "a run is active already" >&2; exit 1; }
same_host() { [ -e "$RES" ] || (cd "$NB/runner"; python3 -B -c 'import host,json,os,sys
if json.load(open(sys.argv[1]))["host"] != {"arch": os.uname().machine, **host.describe()}: sys.exit("not the machine of the preflight, or another kernel: no start")' "$W/preflight.json"); } # later the runner itself compares with the result file
start() { # goes on in the background, also after this shell has ended
    rm -f "$PRIV/exit"; setsid nohup bash "$ME" _run "$@" >> "$PRIV/run.log" 2>&1 < /dev/null & sleep 5; bash "$ME" status; }

case ${1:-} in
keygen) get $GH/FiloSottile/age/releases/download/v1.4.0/${AGE[0]} ${AGE[1]} age/age
    [ -e "$PRIV/machine-key.txt" ] || "$T/age/age-keygen" -o "$PRIV/machine-key.txt" 2>/dev/null
    "$T/age/age-keygen" -y "$PRIV/machine-key.txt" > "$OUT/machine-$A.pub"; echo "public key: $OUT/machine-$A.pub, SHA-256 $(sha256sum < "$OUT/machine-$A.pub" | cut -c1-64)";;
tools) get $GH/leanprover/lean4/releases/download/v4.37.1/${LEAN[0]} ${LEAN[1]} lean/bin/lean
    [ "$A" != x86_64 ] || get $GH/llvm/llvm-project/releases/download/llvmorg-23.1.5/LLVM-23.1.5-Linux-X64.tar.xz f72edb0b36580ece7f52e23858f00c18fad4e87395ea7ad05d7e55c39f8fc78a llvm/bin/clang
    command -v strace >/dev/null || [ -x "$T/strace/usr/bin/strace" ] || (cd "$T"; apt-get download strace; dpkg -x strace_*.deb strace)
    [ -d "$NB/.git" ] || git clone -q $GH/Th0rgal/native-benchmarks "$NB"; git -C "$NB" checkout -q --detach $NB_COMMIT
    [ "$(git -C "$NB" rev-parse HEAD)" = $NB_COMMIT ] && [ -z "$(git -C "$NB" status --porcelain)" ]
    grep -q "$(sha256sum < "$NB/blind/configs.json" | cut -c1-64)" "$NB/blind/freeze.txt"
    environment; echo "tools ok: $(lean --version | cut -c1-20), strace $(strace --version | head -n 1 | grep -o '[0-9.]*$'), configurations as in blind/freeze.txt";;
lanes) environment; cd "$W"
    python3 -I -c 'import json,sys
for c in json.load(open(sys.argv[1])):
    if sys.argv[2] in c["arch"]: print(c["id"],c["commit"],*c["build"])' "$NB/blind/configs.json" "$A" > "$W/lanes.txt"
    while read -r id commit targets; do d=$W/lanes/$id; echo "$(date -u +%T) $id"
        [ -d "$d/.git" ] || git clone -q $GH/lfglabs-dev/lean-native "$d"
        git -C "$d" cat-file -e "$commit^{commit}" 2>/dev/null || git -C "$d" fetch -q origin "$commit"
        git -C "$d" checkout -q --detach "$commit"
        (cd "$d"; export LEAN_NUM_THREADS=8; lake build $targets
         if [ "$id" = lean_native_hybrid ]; then if [ "$A" = x86_64 ]; then cd verification/machine-code/x86-64; bash fetch.sh; cd entry; lake build x86-entry
            else cd verification/machine-code/arm64/entry; lake build arm64-entry; fi; fi) > "$W/logs/$id.log" 2>&1 < /dev/null || { echo "FAILED, see $W/logs/$id.log (public, no programs of the suite)"; exit 1; }
    done < "$W/lanes.txt"; echo "$(wc -l < "$W/lanes.txt") configurations built";;
preflight) # one KNOWN program, the first in blind/SIZES.json, small input: shows faults of the machine in the open. It counts as a start of the runner.
    [ ! -e "$RES" ] || { echo "the evaluation has begun, no preflight any more" >&2; exit 1; }; free; environment; cd "$NB"; rm -f "$W/preflight.json"; log_start "preflight with one known program"
    python3 -u blind/run.py --suite . --configs blind/configs.json --out "$W/preflight.json" --size small divisor_sum; echo "preflight ok";;
unpack) "$T/age/age" -d -i "$PRIV/machine-key.txt" -o "$PRIV/blind-suite.tar" "$2"; echo "$SUITE_SHA  $PRIV/blind-suite.tar" | sha256sum --quiet -c -
    rm -rf "$PRIV/blind-suite"; tar -xf "$PRIV/blind-suite.tar" -C "$PRIV" blind-suite/suite blind-suite/MANIFEST.sha256
    (cd "$PRIV/blind-suite"; grep '  suite/' MANIFEST.sha256 | sha256sum --quiet -c - >/dev/null 2>&1; [ "$(find suite -type f | wc -l)" = "$(grep -c '  suite/' MANIFEST.sha256)" ])
    echo "the packed file has the committed SHA-256, and the suite is unpacked";;
run) [ -n "${2:-}" ] || { echo 'give a reason, for example: run "first start"' >&2; exit 1; }; free; [[ ${3:-} =~ ^(small)?$ ]] || exit 1; same_host; log_start "$2${3:+ (only the small input)}"; start ${3:-};;  # small: only the small input first, for the DGX Spark while its GPU is busy; a later run goes on with the large one
again) # the custodian's file, encrypted for this machine: {"cells": [...], "reason": "..."}
    free; "$T/age/age" -d -i "$PRIV/machine-key.txt" -o "$PRIV/again.json" "$2"; log_start "repeat, as the custodian's file $(sha256sum < "$2" | cut -c1-64) says"; start again;;
_run) exec 9> "$W/lock"; flock -n 9 || exit 1; environment; cd "$NB"; echo "=== $(date -u +%FT%TZ)"
    R=(python3 -u blind/run.py --suite "$PRIV/blind-suite/suite" --configs blind/configs.json --out "$RES"); X=(); Z=(); [ "${2:-}" != small ] || Z=(--size small)
    [ "${2:-}" != again ] || mapfile -d '' X < <(python3 -I -c 'import json,sys
a=json.load(open(sys.argv[1]))
for x in [y for c in a["cells"] for y in ("--again",c)]+["--reason",a["reason"]]: sys.stdout.write(x+"\0")' "$PRIV/again.json")
    code=0; "${R[@]}" --build-only "${X[@]}" || code=$?
    if [ $code = 0 ]; then binaries 9>&-; latest 9>&-
        (while sleep 600; do nice -n 19 taskset -c 0 bash "$ME" _latest || true; done) 9>&- & S=$!
        "${R[@]}" "${Z[@]}" || code=$?; pkill -P $S || true; kill $S 2>/dev/null || true; fi
    latest 9>&-; echo $code > "$PRIV/exit";;
_latest) latest;;
save) latest; [ ! -e "$RES" ] || binaries; (cd "$OUT"; sha256sum -- * > "$W/outbox.sha256"; stat -c '%s %n' -- *);;
status) python3 -I - "$RES" <<'P'
import json,os,sys
r=json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {"programs":{},"built":{},"cells":{}}
n=len(r["programs"]); print(f'built {len(r["built"])} of {n} programs, measured {len(r["cells"])} of {2*n} cells' if n else 'no result file yet: the programs are being built, or the start failed')
P
    if flock -n "$W/lock" true; then echo "not running; last exit code: $(cat "$PRIV/exit" 2>/dev/null || echo "none, it was interrupted")"; else echo running; fi;;
restore) # on a replacement machine: first the binaries, then the latest state, both encrypted again by the custodian for this machine
    free; "$T/age/age" -d -i "$PRIV/machine-key.txt" "$2" | zstd -dc --long=27 | tar -xf - -C "$W" --exclude=outbox/starts.txt
    log_start "no start: state of an earlier machine restored from a file with SHA-256 $(sha256sum < "$2" | cut -c1-64)"; echo restored;;
*) sed -n 2,6p "$ME"; exit 1;;
esac
