% ROC curve for binary classifier
% usage: [X, Y, T, AUC] = perfcurve_roc_cpb(ref, pre, c);
% labeled positive: 1
% unlabeled background data: 0
% a test set with both positive and background data is required
% c = P(s=1 | y=1)

function [X, Y, T, AUC] = perfcurve_roc_cpb(ref, pre, c)
	dE = 1e-8;
	a = unique(pre);	% unique thresholds; remove duplicated values.

	XYT = zeros(size(a, 1), 3);
	
	for i = 1 : size(a, 1)
		t = a(i);
		
		pre_bin = pre >= t;

		TP = sum(ref == 1 & pre_bin == 1);
		FP = sum(ref == 0 & pre_bin == 1);
		% FN = sum(ref == 1 & pre_bin == 0);
		
		Y_TPR = TP / sum(ref == 1);				% TP / (TP + FN)
		
		% X_FPR = FP / sum(ref == 0);			% FP / (FP + TN)
		% X_FPR = (FP - sum(ref == 1) * (1 - c) / c * Y_TPR) / (sum(ref == 0) - sum(ref == 1) * (1 - c) / c);
		X_FPR = (sum(pre_bin == 1) * c - TP) / (size(ref, 1) * c - sum(ref == 1));		% updated on Oct 27, 2020
		
		XYT(i, 1) = X_FPR;
		XYT(i, 2) = Y_TPR;
		XYT(i, 3) = t;
	end

	XYT = sortrows(XYT, 3, 'descend');

	% add origin point
	if XYT(1, 1) + XYT(1, 2) > dE
		tmp = [0 0 max(a) + dE];
		XYT = [tmp; XYT];
	end
	
	X = XYT(:, 1);
	Y = XYT(:, 2);
	T = XYT(:, 3);
	
	% normalize X
	X(X < 0) = 0;
	
	AUC = trapz(X, Y);
end
