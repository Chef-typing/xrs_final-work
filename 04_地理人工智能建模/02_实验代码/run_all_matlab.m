%% MATLAB R2025b 一键运行与自动保存图片脚本（不修改老师任何原始代码）
% 使用方法：
%   1. 将本文件复制到解压后的 flood 文件夹内（与 ann_naive.m、allpixel.csv 在同一目录）。
%   2. 在 MATLAB R2025b 中将“当前文件夹”切换到该 flood 目录。
%   3. 双击打开本文件，点击顶部编辑器中的绿色【运行 (Run)】按钮即可。
%   4. 运行结束后，所有 300 DPI 高清图片与运行指标日志会自动保存到 matlab_outputs 文件夹中。

clc;
close all;

fprintf('==========================================================\n');
fprintf('  地理人工智能建模实验：MATLAB 一键运行与自动存图脚本\n');
fprintf('==========================================================\n');

%% 1. 检查当前目录是否包含老师原始数据与脚本
required_files = {'allpixel.csv', 'head.mat', 'tra_1.csv', 'tst_1.csv', ...
                  'ann_naive.m', 'ann_pbl.m', 'MF2.m', 'F2.m', 'F3.m', ...
                  'perfcurve_roc_cpb.m', 'imwriteasc.m', 'imwriteasc2.m'};
for k = 1:numel(required_files)
    if ~isfile(required_files{k})
        error(['当前目录缺少文件：', required_files{k}, ...
               '。请先在 MATLAB 中将当前文件夹切换到 flood 目录后再运行！']);
    end
end

%% 2. 检查 3 个必备工具箱是否已安装
if isempty(which('patternnet'))
    error('缺少 Deep Learning Toolbox！请在 MATLAB 顶部点击 Home -> Add-Ons -> Get Add-Ons 搜索并安装 Deep Learning Toolbox。');
end
if isempty(which('perfcurve'))
    error('缺少 Statistics and Machine Learning Toolbox！请在 Add-Ons 中搜索并安装该工具箱。');
end
if isempty(which('imshow'))
    error('缺少 Image Processing Toolbox！请在 Add-Ons 中搜索并安装该工具箱。');
end
fprintf('[检查通过] 原始文件与 3 个必备工具箱均已就绪。\n');

%% 3. 创建输出目录并开启命令行日志记录
out_dir = fullfile(pwd, 'matlab_outputs');
if ~isfolder(out_dir)
    mkdir(out_dir);
end
log_file = fullfile(out_dir, 'matlab_运行结果日志.txt');
if isfile(log_file)
    delete(log_file);
end
diary(log_file);
diary on;

fprintf('运行时间：%s\n', char(datetime('now', 'Format', 'yyyy-MM-dd HH:mm:ss')));
fprintf('MATLAB 版本：%s\n', version);
fprintf('工作目录：%s\n\n', pwd);

%% 4. 运行模型一：老师原代码 ann_naive.m
fprintf('----------------------------------------------------------\n');
fprintf('[步骤 1/2] 正在运行 ann_naive.m（读取 2.2 GB 数据需 1~3 分钟，请耐心等待）...\n');
fprintf('----------------------------------------------------------\n');
close all;
t1 = tic;
ann_naive;
fprintf('ann_naive.m 运行完成，耗时 %.1f 秒。\n', toc(t1));

% 保存 Naive ANN 指标
naive_res.p_best      = p_best;
naive_res.c2          = c2;
naive_res.F_default   = Fscore1;
naive_res.r_default   = r1;
naive_res.p_default   = p1;
naive_res.F_best      = Fscore2;
naive_res.r_best      = r2;
naive_res.p_best_prec = p2;
naive_res.auc_pb      = auc_roc_pb;
naive_res.auc_pbc     = auc_roc_pbc;

% 自动保存 ann_naive.m 弹出的 3 幅图
figs = findobj(0, 'Type', 'figure');
[~, idx] = sort([figs.Number]);
figs = figs(idx);
if numel(figs) >= 3
    exportgraphics(figs(1), fullfile(out_dir, '图1_特征因子分布图_FeatureMap.png'), 'Resolution', 300);
    exportgraphics(figs(2), fullfile(out_dir, '图2a_NaiveANN_ROC曲线.png'), 'Resolution', 300);
    exportgraphics(figs(3), fullfile(out_dir, '图3a_NaiveANN_全区预测概率图.png'), 'Resolution', 300);
    fprintf('已保存 Naive ANN 全部 3 张原图到 matlab_outputs/。\n');
end

%% 5. 运行模型二：老师原代码 ann_pbl.m
fprintf('\n----------------------------------------------------------\n');
fprintf('[步骤 2/2] 正在运行 ann_pbl.m（同样需 1~3 分钟，请耐心等待）...\n');
fprintf('----------------------------------------------------------\n');
close all;
t2 = tic;
ann_pbl;
fprintf('ann_pbl.m 运行完成，耗时 %.1f 秒。\n', toc(t2));

% 保存 PBL-ANN 指标
pbl_res.c_cal       = c;
pbl_res.p_best      = p_best;
pbl_res.c2          = c2;
pbl_res.F_default   = Fscore1;
pbl_res.r_default   = r1;
pbl_res.p_default   = p1;
pbl_res.F_best      = Fscore2;
pbl_res.r_best      = r2;
pbl_res.p_best_prec = p2;
pbl_res.auc_pb      = auc_roc_pb;
pbl_res.auc_pbc     = auc_roc_pbc;

% 自动保存 ann_pbl.m 弹出的 ROC 曲线与概率图（图 1 特征图与上面相同无需重复）
figs = findobj(0, 'Type', 'figure');
[~, idx] = sort([figs.Number]);
figs = figs(idx);
if numel(figs) >= 3
    exportgraphics(figs(2), fullfile(out_dir, '图2b_PBLANN_ROC曲线.png'), 'Resolution', 300);
    exportgraphics(figs(3), fullfile(out_dir, '图3b_PBLANN_全区预测概率图.png'), 'Resolution', 300);
    fprintf('已保存 PBL-ANN 的 ROC 曲线与全区概率图到 matlab_outputs/。\n');
end

%% 6. 顺带绘制 1 张简洁的测试集主要精度对比柱状图
f_bar = figure('Color', 'w', 'Position', [100, 100, 820, 420]);
vals = [
    naive_res.F_default, pbl_res.F_default;
    naive_res.r_default, pbl_res.r_default;
    naive_res.F_best,    pbl_res.F_best;
    naive_res.auc_pb,    pbl_res.auc_pb;
    naive_res.auc_pbc,   pbl_res.auc_pbc
];
b = bar(vals, 'grouped');
b(1).FaceColor = [0.29 0.56 0.85];
b(2).FaceColor = [0.85 0.33 0.31];
set(gca, 'XTickLabel', {'F-score(0.5)', 'Recall(0.5)', 'F-score(最优阈值)', 'PB-AUC', 'PBC-AUC'});
ylim([0 1.12]);
ylabel('指标数值');
title('Naive ANN 与 PBL-ANN 测试集主要精度指标对比');
legend({'Naive ANN（未校准）', 'PBL-ANN（校准后）'}, 'Location', 'northwest');
grid on;
box off;

% 在柱子上方标注数值
for s = 1:2
    xtips = b(s).XEndPoints;
    ytips = b(s).YEndPoints;
    labels = string(compose('%.4f', b(s).YData));
    text(xtips, ytips + 0.015, labels, 'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 8.5);
end
exportgraphics(f_bar, fullfile(out_dir, '图4_模型测试集精度对比图.png'), 'Resolution', 300);

%% 7. 打印清晰的结果汇总表（方便直接抄入 Word 报告）
fprintf('\n==========================================================\n');
fprintf('  实验结果汇总（可直接填入 Word 报告表 1）\n');
fprintf('==========================================================\n');
fprintf('指标                        | Naive ANN  | PBL-ANN\n');
fprintf('----------------------------|------------|------------\n');
fprintf('校准常数 c                  | 未校准     | %.4f\n', pbl_res.c_cal);
fprintf('最优阈值 p_best             | %.4f     | %.4f\n', naive_res.p_best, pbl_res.p_best);
fprintf('默认阈值(0.5) F-score       | %.4f     | %.4f\n', naive_res.F_default, pbl_res.F_default);
fprintf('默认阈值(0.5) Recall        | %.4f     | %.4f\n', naive_res.r_default, pbl_res.r_default);
fprintf('默认阈值(0.5) Precision     | %.4f     | %.4f\n', naive_res.p_default, pbl_res.p_default);
fprintf('最优阈值 F-score            | %.4f     | %.4f\n', naive_res.F_best, pbl_res.F_best);
fprintf('传统 PB-AUCROC（绿线）      | %.4f     | %.4f\n', naive_res.auc_pb, pbl_res.auc_pb);
fprintf('校准 PBC-AUCROC（红线）     | %.4f     | %.4f\n', naive_res.auc_pbc, pbl_res.auc_pbc);
fprintf('==========================================================\n');
fprintf('全部图片与日志已保存到：%s\n', out_dir);

diary off;
