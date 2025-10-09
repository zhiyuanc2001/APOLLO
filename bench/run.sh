BASE_PATH="your dir"
export PYTHONPATH=${BASE_PATH}/bench

AGENT_TYPE=tool-calling


# MODEL=Qwen3-8B-think
MODEL=Llama-3.1-8B-Instruct

for TURN in 4; do
    echo "Running TURN: ${TURN}"
    DATA_PATH=${BASE_PATH}/bench/task_data/task_tool8_turn${TURN}.json
    
    for TASK_DOMAIN in commute travel entertainment food; do
        echo "Running task domain: ${TASK_DOMAIN}"
        
        python3 ${BASE_PATH}/bench/run.py \
            --model ${MODEL} \
            --agent-strategy ${AGENT_TYPE} \
            --max-num-steps 10 \
            --max-concurrency 5 \
            --task-path ${DATA_PATH} \
            --task-domain ${TASK_DOMAIN} \
            --log-dir ${BASE_PATH}/bench/results/results/${AGENT_TYPE}/${MODEL}/turn${TURN}
    done
done