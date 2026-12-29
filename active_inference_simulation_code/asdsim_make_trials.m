function MDP = asdsim_make_trials(mdp, config)
%ASDSIM_MAKE_TRIALS Create multi-trial MDP array with the location switch.

arguments
    mdp (1,1) struct
    config (1,1) struct
end

N = config.N;
N_left = floor(N / 4);

MDP = repmat(mdp, 1, N);

for i = 1:N_left
    MDP(i).D{1} = [1; 0];
end

for i = (N_left + 1):N
    MDP(i).D{1} = [0; 1];
    for j = 1:3
        MDP(i).A{3}(:,:,j) = asdsim_cue_likelihood(config.new_p_cue1_r);
        MDP(i).A{4}(:,:,j) = asdsim_cue_likelihood(config.new_p_cue2_r);
    end
end
end
