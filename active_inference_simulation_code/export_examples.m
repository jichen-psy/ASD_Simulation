function export_examples(folder)
% Recreate the ten seed-1 examples and retain the inputs for policy replay.
if ~isfolder(folder), mkdir(folder); end
ids = [5 1 2 3 4];
for env = 1:5
    for agent = [0 ids(env)]
        [result, MDP] = simulate_run("example",agent,env,1);
        assert(result.config.solver == "tutorial");
        name = sprintf('%c%d',64+env,agent);
        result.prob = reshape([MDP.P],3,[])';
        result.prob = result.prob(:,2:3);
        if env == 1
            fields = {'B','o','erp','tau','a','d','a_0','d_0','C','w','alpha','G','F','P'};
            result.MDP = rmfield(MDP,setdiff(fieldnames(MDP),fields));
        end
        save(fullfile(folder,[name '.mat']),'result','-v7');
        fprintf('%s error trials: %s\n',name,mat2str(find(result.action~=result.truth)'));
    end
end
end
