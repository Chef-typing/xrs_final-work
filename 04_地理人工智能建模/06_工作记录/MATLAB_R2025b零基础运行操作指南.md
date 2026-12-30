# MATLAB R2025b 零基础运行操作指南（广州市城市内涝实验）

这份文档专门写给**完全没用过 MATLAB** 的同学，照着步骤一步步点，就能用 **MATLAB R2025b** 把老师给的 `flood.zip` 代码真实跑一遍，导出全部实验结果图和控制台数据。

---

## 一、运行前准备（2 分钟）

### 1.1 解压到一个“纯英文路径”的文件夹
- 请把老师给的 `flood.zip` 解压到一个**路径里不含中文、不含空格**的位置（MATLAB 在纯英文路径下最稳，不容易出现莫名其妙的读文件报错）：
  - **Windows 电脑**推荐：`D:\flood\`（或 `C:\flood\`）
  - **Mac 电脑**推荐：`/Users/你的英文用户名/Desktop/flood/`
- 打开解压后的 `flood` 文件夹，确认里面能直接看到这些文件（不要多套一层 `flood\flood\`）：
  - `ann_naive.m`、`ann_pbl.m`（两个核心运行脚本）
  - `F2.m`、`F3.m`、`MF2.m`、`perfcurve_roc_cpb.m`、`imwriteasc.m`、`imwriteasc2.m`（6 个辅助函数）
  - `allpixel.csv`（2.22 GB）、`head.mat`、`tra_1.csv`、`tst_1.csv`
- **建议保留原 `flood.zip` 压缩包做备份**：因为运行完后代码会自动覆写文件夹里的 `ANN_naive.asc` 和 `ANN_pbl.asc`。

### 1.2 认识一下 MATLAB R2025b 的界面
打开 MATLAB R2025b 后，界面主要分 4 块（英文界面 / 中文界面位置完全一样）：
1. **顶部菜单栏**：有 **Home（主页）** 和 **Editor（编辑器）** 选项卡；运行代码最重要的绿三角按钮 **Run（运行）** 就在 Editor 选项卡里。
2. **左侧文件栏（Files / Current Folder）**：显示你当前所在文件夹里的文件，必须先切到 `flood` 文件夹才能运行。
3. **中间上方编辑器（Editor）**：双击 `.m` 文件后会在这里打开代码。
4. **中间下方命令行窗口（Command Window）**：带 `>>` 提示符的地方，敲命令回车即可执行；模型算出来的精度数字也会打印在这里。

---

## 二、检查 3 个必备工具箱（只需检查一次）

老师的代码用到了 MATLAB 的 3 个官方工具箱（学校正版授权一般全包含）：
1. **Deep Learning Toolbox**（深度学习工具箱，提供 `patternnet` 和 `train`）
2. **Statistics and Machine Learning Toolbox**（统计与机器学习工具箱，提供 `perfcurve`）
3. **Image Processing Toolbox**（图像处理工具箱，提供 `imshow`）

**怎么检查装没装？**
在命令行窗口 `>>` 后面输入下面这行代码，按回车：

```matlab
ver
```

往下翻看列表里有没有上面这 3 个英文名字。

**如果缺了某一个怎么办？**
1. 点击 MATLAB 顶部菜单 **Home（主页）** → 点 **Add-Ons（附加功能）** → **Get Add-Ons（获取附加功能）**。
2. 在弹出的搜索框里直接搜缺少的英文名字（例如 `Deep Learning Toolbox`）。
3. 点进去点击 **Install（安装）**，登录你的校园 MathWorks 账号，等它自动装完即可（一般几分钟）。

---

## 三、切换工作目录到 `flood` 文件夹（最关键的一步！）

这一步没做的话，运行代码一定会报 `File not found`。下面两种方法任选其一：

- **方法 1（鼠标点，最简单）**：
  在 MATLAB 顶部地址栏左边，点击那个**带绿色箭头的小文件夹图标（Browse for folder）**，在弹窗里找到并选中你的 `flood` 文件夹，点“选择文件夹”。选好后，左侧 **Files** 列表里应该能直接看到 `ann_naive.m`、`allpixel.csv` 等文件。
- **方法 2（命令行敲一行）**：
  在命令行窗口 `>>` 后输入并回车（把引号里换成你的实际路径）：
  - Windows 示例：`cd('D:\flood')`
  - Mac 示例：`cd('/Users/mico/Desktop/flood')`

---

## 四、运行代码并出图（两种方式任选其一）

### 方式 A：最省事的一键自动版（强烈推荐！）

我已经帮你写好了一个**不改老师任何一行原代码**的辅助运行脚本：`02_实验代码/run_all_matlab.m`。

1. 把 `run_all_matlab.m` 复制粘贴到你的 `flood` 文件夹里（和 `ann_naive.m` 放一起）。
2. 在 MATLAB 左侧 **Files** 栏里**双击打开 `run_all_matlab.m`**。
3. 点击顶部 **Editor（编辑器）** 选项卡里的绿色三角形 **Run（运行）** 按钮（或者直接按键盘 `F5`）。
4. **耐心等待 3~6 分钟**：
   - 运行时左下角会显示 **`Busy`**（忙碌），说明电脑正在读取 2.22 GB 的 `allpixel.csv` 并全区预测，**千万不要以为卡死而强行关闭**！
   - 中途会弹出一个灰白色的 **Neural Network Training** 训练进度小窗口，**什么都不用点**，等几秒它自己就会跑完。
5. 等左下角 `Busy` 消失、命令行重新出现 `>>` 并提示 `全部图片与日志已保存到：.../matlab_outputs` 时，就大功告成了！
6. 打开 `flood/matlab_outputs/` 文件夹，里面已经自动生成好了：
   - `图1_特征因子分布图_FeatureMap.png`
   - `图2a_NaiveANN_ROC曲线.png`、`图2b_PBLANN_ROC曲线.png`
   - `图3a_NaiveANN_全区预测概率图.png`、`图3b_PBLANN_全区预测概率图.png`
   - `图4_模型测试集精度对比图.png`
   - `matlab_运行结果日志.txt`（里面整理好了可直接抄进 Word 表格的全部数值）

---

### 方式 B：手动分别运行老师两个原文件（原汁原味）

如果你想自己一步步点老师的原文件来体验，按下面步骤操作即可：

#### 第一步：运行 `ann_naive.m`（传统神经网络模型）
1. 在左侧 **Files** 栏双击打开 `ann_naive.m`。
2. 点顶部绿色三角形 **Run（运行）** 按钮（或按 `F5`）。
3. 等待 1~3 分钟（左下角显示 `Busy` 属正常现象；会弹出训练小窗口，无需操作）。
4. 运行完成后，屏幕会弹出 **3 个图形窗口**：
   - **Figure 1**：`Feature map`（广州市归一化高程 DEM 灰度图）
   - **Figure 2**：Naive ANN 模型的 ROC 曲线图（绿线 PB，红线 PBC）
   - **Figure 3**：Naive ANN 的 `class probability`（全区预测概率灰度图）
5. **保存图片**：在每个图形窗口左上角点 **File（文件）→ Save As...（另存为）**，保存类型选 **PNG image (`*.png`)**，分别命名为 `Naive_特征图.png`、`Naive_ROC.png`、`Naive_概率图.png`。
   - （或者在每个图窗右上角鼠标悬停，点小软盘/导出图标也可以保存 PNG。）
6. **记录命令行数值**：看下方 **Command Window（命令行窗口）**，把打印出的这两行复制记下来：
   ```text
   default threshold F-r-p: ...
   best threshold F-r-p: ...
   ```

#### 第二步：清理窗口，再运行 `ann_pbl.m`（PBL 校准模型）
1. **先清屏防混淆**：在命令行窗口 `>>` 后输入下面这行并回车，把刚才的 3 个图关掉：
   ```matlab
   close all; clear
   ```
2. 在左侧 **Files** 栏双击打开 `ann_pbl.m`，点击顶部绿色 **Run（运行）** 按钮。
3. 同样等待 1~3 分钟，跑完后再次弹出 3 个图形窗口：
   - **Figure 1**：还是 `Feature map`（和之前完全一样，不用重复存）
   - **Figure 2**：PBL-ANN 模型的 ROC 曲线图（保存为 `PBL_ROC.png`）
   - **Figure 3**：PBL-ANN 的 `class probability` 全区概率图（保存为 `PBL_概率图.png`）
4. 复制命令行打印出的两行 `default threshold F-r-p` 和 `best threshold F-r-p`。
5. 如果还想知道 PBL 算出来的校准常数 `c` 和最优阈值 `p_best`，在命令行直接输入下面两行回车即可看到：
   ```matlab
   disp(['校准常数 c = ', num2str(c)])
   disp(['最优阈值 p_best = ', num2str(p_best)])
   ```

---

## 五、新手最常见报错排查表

| 报错提示 / 现象 | 原因 | 解决方法 |
|---|---|---|
| `File 'allpixel.csv' not found` | 当前目录没切到 `flood` 文件夹 | 重新看第三步，确保左侧文件列表能直接看到 `allpixel.csv` |
| `Unrecognized function or variable 'patternnet'` | 没装深度学习工具箱 | Add-Ons 里搜索安装 `Deep Learning Toolbox` |
| `Unrecognized function or variable 'perfcurve'` | 没装统计机器学习工具箱 | Add-Ons 里搜索安装 `Statistics and Machine Learning Toolbox` |
| `Unrecognized function or variable 'imshow'` | 没装图像处理工具箱 | Add-Ons 里搜索安装 `Image Processing Toolbox` |
| 弹出黄色警告 `dlmread is not recommended` | R2025b 提醒旧函数即将淘汰 | **完全不用管**，只是提示不是报错，程序会继续正常运行 |
| 跑了 1 分钟没反应、界面点不动 | 正在读 2.22 GB 文件或写 225 MB 栅格 | 看最左下角是不是显示 `Busy`，耐心等 2~3 分钟即可 |
| 报 `Out of memory`（内存不足） | 电脑内存小于 16 GB 或开了太多软件 | 先关掉浏览器、微信等占内存的软件，再重启 MATLAB 重跑；不建议用网页版 MATLAB Online 跑 2.2 GB 文件 |
| 保存图片时中文标题乱码或图太糊 | 直接截图分辨率低 | 推荐用 **方式 A**（脚本自动按 300 DPI 导出高清 PNG），清晰度直接满足 Word 报告要求 |

---

## 六、跑完之后怎么放到 Word 报告里？

如果你用 MATLAB R2025b 跑出了新的原生图片和 `matlab_运行结果日志.txt`：
- 可以直接自己打开 Word 替换对应图片和表 1 里的数字；
- 也可以直接把 `matlab_outputs` 文件夹发给我，我帮你**一键替换进 Word 报告并更新推送到 GitHub**，保证排版、字号、全黑字体和文字分析与 MATLAB 实际数字完全对应。
