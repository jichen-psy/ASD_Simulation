function mdp = asdsim_build_mdp(config)
%ASDSIM_BUILD_MDP Build and validate the base SPM MDP structure.

arguments
    config (1,1) struct
end



T = config.T;

D = cell(1, 2);
D{1} = [1; 0];
D{2} = [1; 0; 0];

d = cell(1, 2);
d{1} = [config.prior_left; config.prior_right] .* config.kd;
d{2} = [1; 0; 0];

A = cell(1, 4);
A{1}(:,:,1) = [1 1; 0 0; 0 0];
A{1}(:,:,2) = [0 0; 1 0; 0 1];
A{1}(:,:,3) = [0 0; 0 1; 1 0];

A{2}(:,:,1) = [1 1; 0 0; 0 0];
A{2}(:,:,2) = [0 0; 1 1; 0 0];
A{2}(:,:,3) = [0 0; 0 0; 1 1];

for i = 1:3
    A{3}(:,:,i) = asdsim_cue_likelihood(config.p_cue1_r);
    A{4}(:,:,i) = asdsim_cue_likelihood(config.p_cue2_r);
end

a = cell(1, 4);
a{1} = A{1} .* 200;
a{2} = A{2} .* 200;
for i = 1:3
    a{3}(:,:,i) = asdsim_cue_likelihood(config.p_cue1);
    a{4}(:,:,i) = asdsim_cue_likelihood(config.p_cue2);
end
a{3} = a{3} .* config.ka(1);
a{4} = a{4} .* config.ka(2);

B = cell(1, 2);
B{1}(:,:,1) = [1 0; 0 1];
B{2}(:,:,1) = [1 1 1; 0 0 0; 0 0 0];
B{2}(:,:,2) = [0 0 0; 1 1 1; 0 0 0];
B{2}(:,:,3) = [0 0 0; 0 0 0; 1 1 1];

No = [size(A{1}, 1), size(A{2}, 1), size(A{3}, 1), size(A{4}, 1)];
C = cell(1, 4);
for i = 1:4
    C{i} = zeros(No(i), T);
end
C{1}(:,:) = [0 0; 0 config.reward; 0 -config.reward];

V(:,:,1) = [1 1];
V(:,:,2) = [2 3];

mdp = struct();
mdp.T = T;
mdp.V = V;
mdp.A = A;
mdp.B = B;
mdp.C = C;
mdp.D = D;
mdp.d = d;
mdp.d_0 = mdp.d;
mdp.a = a;
mdp.a_0 = mdp.a;

mdp.eta = config.eta;
mdp.omega = config.omega;
mdp.alpha = config.alpha;
mdp.beta = config.beta;
mdp.erp = config.erp;
mdp.tau = config.tau;

label.factor{1} = 'positions';
label.name{1} = {'left', 'right'};
label.factor{2} = 'choice states';
label.name{2} = {'start', 'choose left', 'choose right'};
label.modality{1} = 'feedback';
label.outcome{1} = {'correct', 'wrong'};
label.modality{2} = 'action';
label.outcome{2} = {'start', 'choose left', 'choose right'};
label.modality{3} = 'visual cue';
label.outcome{3} = {'case left', 'case right'};
label.modality{4} = 'social cue';
label.outcome{4} = {'case left', 'case right'};
label.action{2} = {'left', 'right'};
mdp.label = label;

mdp = spm_MDP_check(mdp);
end
