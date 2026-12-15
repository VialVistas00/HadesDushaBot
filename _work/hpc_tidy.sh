#!/bin/bash
# 整理 hades 项目文件。只碰我自己的东西，用户的 7 个项目目录一律不动。
set -u
cd "$HOME"

echo "=== 1. 建目录结构 ==="
mkdir -p hades/{train,scripts,sbatch,logs}

echo "=== 2. 移动散落的脚本 ==="
for f in hpc_fixver.sh hpc_download.sh hpc_dl_modelscope.sh hpc_dl3b.sh hades_setup.sh; do
    [ -f "$f" ] && mv -v "$f" hades/scripts/ 2>&1 | sed 's/^/  /'
done

echo "=== 3. 移动 sbatch ==="
for f in hades_train.sbatch hades_dl.sbatch; do
    [ -f "$f" ] && mv -v "$f" hades/sbatch/ 2>&1 | sed 's/^/  /'
done

echo "=== 4. 移动日志 ==="
for f in hades_setup.log hades_fix.log hades_dl.log hades_dl2.log hades_dl3.log hades-dl-548.log hades-dl-548.err; do
    [ -f "$f" ] && mv -v "$f" hades/logs/ 2>&1 | sed 's/^/  /'
done

echo "=== 5. 挪训练工程（hades-train -> hades/train）==="
if [ -d hades-train ]; then
    shopt -s dotglob
    mv hades-train/* hades/train/ 2>/dev/null
    shopt -u dotglob
    rmdir hades-train 2>/dev/null && echo "  已移除空目录 hades-train"
fi

echo "=== 6. 修正脚本内的旧路径 ==="
# sbatch 里写死了 $HOME/hades-train，搬家后要改
if [ -f hades/sbatch/hades_train.sbatch ]; then
    sed -i 's|\$HOME/hades-train|\$HOME/hades/train|g' hades/sbatch/hades_train.sbatch
    sed -i 's|/home/cyp/hades-train|/home/cyp/hades/train|g' hades/sbatch/hades_train.sbatch
    echo "  已改 hades_train.sbatch 里的路径"
fi
# 训练脚本里的日志路径
if [ -f hades/scripts/hpc_fixver.sh ]; then
    sed -i 's|\$HOME/hades_fix.log|\$HOME/hades/logs/hades_fix.log|g' hades/scripts/hpc_fixver.sh
fi

echo "=== 7. 结果 ==="
find hades -type f | sort | sed 's/^/  /'
echo
echo "--- 仍留在 ~ 顶层的东西（不动）---"
ls -d */ 2>/dev/null | sed 's/^/  /'
