function extracted = asdsim_extract_result(MDP, config)
%ASDSIM_EXTRACT_RESULT Extract common result arrays from a simulated MDP.

arguments
    MDP (1,:) struct
    config (1,1) struct
end

N = config.N;
N_left = floor(N / 4);

action = zeros(N, 1);
cue1 = zeros(N, 1);
cue2 = zeros(N, 1);
pos_prior = zeros(N, 2);
learn_cue1_hist = zeros(N, 2);
true_cue1_hist = zeros(N, 2);
learn_cue2_hist = zeros(N, 2);
true_cue2_hist = zeros(N, 2);
truth = [2 * ones(N_left, 1); 3 * ones(N - N_left, 1)];

for i = 1:N
    action(i) = MDP(i).u(2);
    cue1(i) = MDP(i).o(3, 1) + 1;
    cue2(i) = MDP(i).o(4, 1) + 1;
    pos_prior(i,:) = MDP(i).d{1,1};

    truthIndex = truth(i) - 1;
    learn_cue1_hist(i,:) = MDP(i).a{1,3}(1:2, truthIndex);
    true_cue1_hist(i,:) = MDP(i).A{1,3}(1:2, truthIndex);
    learn_cue2_hist(i,:) = MDP(i).a{1,4}(1:2, truthIndex);
    true_cue2_hist(i,:) = MDP(i).A{1,4}(1:2, truthIndex);
end

extracted = struct();
extracted.action = action;
extracted.truth = truth;
extracted.cue1 = cue1;
extracted.cue2 = cue2;
extracted.pos_prior = pos_prior;
extracted.learn_cue1_hist = learn_cue1_hist;
extracted.true_cue1_hist = true_cue1_hist;
extracted.learn_cue2_hist = learn_cue2_hist;
extracted.true_cue2_hist = true_cue2_hist;
extracted.false_count = sum(truth ~= action);
end
