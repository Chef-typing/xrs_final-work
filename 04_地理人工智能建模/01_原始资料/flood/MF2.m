function C=MF2(ref,pre)
	Cs=[];
	for c=0.1:0.1:0.9
		clear pre2
		pre2=double(pre>=c);
		Cs(end+1,:)=[c F2(ref,pre2)];
	end
	Cs=sortrows(Cs,2);
	cbest=Cs(end,1);
	
	Cs=[];
	for c=cbest-0.09:0.01:cbest+0.09
		clear pre2
		pre2=double(pre>=c);
		Cs(end+1,:)=[c F2(ref,pre2)];
	end
	Cs=sortrows(Cs,2);
	cbest=Cs(end,1);

	Cs=[];
	for c=cbest-0.009:0.001:cbest+0.009
		clear pre2
		pre2=double(pre>=c);
		Cs(end+1,:)=[c F2(ref,pre2)];
	end
	Cs=sortrows(Cs,2);
	cbest=Cs(end,1);	
	
	C=cbest;
end