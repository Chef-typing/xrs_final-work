% calculate F3 score with prevalence calibration(lwk) 
% [F, r, p]=F3(ref,pre,c)
% c=P(s=1|y=1)
function [F, r, p]=F3(ref,pre,c)
	TP=sum(ref==1 & pre==1);
	TN=sum(ref==0 & pre==0);
	FP=sum(ref==0 & pre==1);
	FN=sum(ref==1 & pre==0);
	if TP+FP>0
		F=2*(1-c)*TP/((1-c)*(TP+FN)+c*FP);
		r=TP/(TP+FN);
		p=(1-c)/c*TP/FP;
	else
		F=0;
		r=0;
		p=0;
	end
end	