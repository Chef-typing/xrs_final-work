% calculate F2 score without prevalence calibration(lwk) 
% F=F2(ref,pre)
function F=F2(ref,pre)
	TP=sum(ref==1 & pre==1);
	TN=sum(ref==0 & pre==0);
	FP=sum(ref==0 & pre==1);
	FN=sum(ref==1 & pre==0);
	if TP+FP>0
		F=2*TP/(TP+FN+FP);
	else
		F=0;
	end
end	