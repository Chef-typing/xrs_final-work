% train a PBL model using positive + background samples
% the classifier is a binary ANN model, but now background data are treated as unlabeled data, and the class posterior probability is calibrated

% read image
allpixel = dlmread('allpixel.csv');	
allpixel = allpixel(:,1:end-2);			% the last two columns are sample coordinates and hence skipped

% load header info
load('head.mat');

figure; imshow(reshape(allpixel(:, 2), nrows, ncols), [0 1]); title('Feature map')

% training samples
data1 = dlmread('tra_1.csv', ',', 1, 0);		% skip the first header line
tra_x = data1(:, 2:end-4);						% the last four columns are sample coordinates and hence skipped
tra_y = data1(:, 1);							% first column

% test samples
data2 = dlmread('tst_1.csv', ',', 1, 0);		% skip the first header line
tst_x = data2(:, 2:end-4);						% the last four columns are sample coordinates and hence skipped
tst_y = data2(:, 1);							% first column

rng('default');			% Mersenne Twister algorithm with seed 0.

% training a feedforward network
net = patternnet(15);
net.divideParam.trainRatio = 0.75;		% training
net.divideParam.valRatio = 0.25;		% validation
net.divideParam.testRatio = 0.0;		% test
net = train(net, tra_x', tra_y');

% estimate a calibration constant c: Pr(s=1|y=1)
ypre = net(tra_x');
ypre = ypre';
ind = tra_y == 1;		% only positive samples are used to estimate c
% c = mean(ypre(ind));			%0.8843909
% c = median(ypre(ind));			%0.8843909
c = mean(ypre(ind & ypre > quantile(ypre(ind), 0.5)));


% evaluation
ypre = net(tst_x');		% class posterior probability: Pr(y=1|x)
ypre = ypre';

%%%%%%%%%%%%%% the calibration equation of PBL
ypre = (1 - c) / c * ypre ./ (1 - ypre);	
ypre(ypre > 1) = 1;
ypre(ypre < 0) = 0;
%%%%%%%%%%%%%% the calibration equation of PBL

% threshold selection
p_best = MF2(tst_y, ypre);
ind0=tst_y==0;
pri_y1 = sum(ypre(ind0)>=p_best, 'all')/sum(ind0);
c2 = sum(tst_y==1)/(sum(tst_y==1)+pri_y1*sum(tst_y==0));

% evaluation: F score, recall, precision
ybin1 = ypre >= 0.5;
ybin2 = ypre >= p_best;
[Fscore1, r1, p1] = F3(tst_y, ybin1, c2);	% calibrated
[Fscore2, r2, p2] = F3(tst_y, ybin2, c2);	% calibrated
disp(['default threshold F-r-p: ', num2str(Fscore1), ', ', num2str(r1), ', ', num2str(p1)]);
disp(['best threshold F-r-p: ', num2str(Fscore2), ', ', num2str(r2), ', ', num2str(p2)]);

% evaluation: ROC curve
figure; hold on; box on;

% naive
[X, Y, T, AUC] = perfcurve(tst_y,  ypre, '1');					% with presence-absence data
auc_roc_pb = AUC;								
plot(X, Y, '-g')
leg1 = ['PB: AUCROC = ', num2str(auc_roc_pb, '%.4f')];

% calibrated
[X, Y, T, AUC] = perfcurve_roc_cpb(tst_y, ypre, c2);			% with presence-background data
auc_roc_pbc = AUC;								
plot(X, Y, '-r')		
leg2 = ['PBC: AUCROC = ', num2str(auc_roc_pbc, '%.4f')];

ylabel('True positive rate (TPR)')
xlabel('False positive rate (FPR)')
xlim([0 1])
xticks([0 0.2 0.4 0.6 0.8 1])		
yticks([0 0.2 0.4 0.6 0.8 1])
hleg = legend(gca, leg1, leg2, 'location', 'south');
legend(gca, 'boxoff');	


% mapping
pre_all = net(allpixel');

%%%%%%%%%%%%%% the calibration equation of PBL
pre_all = (1 - c) / c * pre_all ./ (1 - pre_all);	
pre_all(pre_all > 1) = 1;
pre_all(pre_all < 0) = 0;
%%%%%%%%%%%%%% the calibration equation of PBL

pre_all = reshape(pre_all, nrows, ncols);
pre_all(nind) = -9999;								% nodata value
figure; imshow(pre_all); title('class probability');

% write ESRI ASCII file
output = 'ANN_pbl.asc';
imwriteasc2(output, pre_all, xllcorner, yllcorner, nrows, ncols, cellsize, nodata)

% clear