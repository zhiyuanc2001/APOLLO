set -x

# this is used to redirect the verl package we adjust
export PYTHONPATH="your base dir/verl_train:$PYTHONPATH"
export VLLM_USE_V1=1
export CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7

num_gpus=8

# ================= data/model/tool =================
DATA_ROOT="your base dir/verl_train"
export TENSORBOARD_DIR=${DATA_ROOT}/verl_log

# wandb
project_name=apollow
experiment_name=qwen3-8b
default_local_dir=${DATA_ROOT}/verl_checkpoint/$experiment_name


train_data=${DATA_ROOT}/data/train_turn4.parquet
test_data=${DATA_ROOT}/data/test_turn4.parquet
train_files="['${train_data}']"
test_files="['${test_data}']"

data_cls_path=${DATA_ROOT}/apollow.py
tool_config_path=${DATA_ROOT}/apollow_tool_config.yaml

model_path=${DATA_ROOT}/models/huggingface.co/Qwen/Qwen3-8B


# ================= algorithm =================
adv_estimator=grpo

use_kl_in_reward=False
kl_coef=0.0
use_kl_loss=True
kl_loss_coef=0.001

clip_ratio_low=0.2
clip_ratio_high=0.28

max_turns=10
max_prompt_length=9216
max_response_length=4096
actor_lr=1e-6

train_batch_size=256
ppo_mini_batch_size=128
ppo_micro_batch_size_per_gpu=128
n_resp_per_prompt=8
n_resp_per_prompt_val=16
gpu_memory_utilization=0.6

save_step=5
train_epoch=15

# ================= perfomance =================
# infer_tp=4 # vllm
# train_sp=4 # train

infer_tp=1 # vllm
train_sp=1 # train
offload=True

actor_max_token_len_per_gpu=$(( (max_prompt_length + max_response_length) * 1 ))
log_prob_max_token_len_per_gpu=$(( actor_max_token_len_per_gpu * 4 ))
log_val_generations=1

# ================= run =================

python3 -m verl.trainer.main_ppo \
    algorithm.adv_estimator=$adv_estimator \
    algorithm.use_kl_in_reward=$use_kl_in_reward \
    algorithm.kl_ctrl.kl_coef=$kl_coef \
    data.train_files="$train_files" \
    data.val_files="$test_files" \
    data.return_raw_chat=True \
    data.train_batch_size=$train_batch_size \
    data.max_prompt_length=$max_prompt_length \
    data.max_response_length=$max_response_length \
    data.filter_overlong_prompts=True \
    data.truncation='error' \
    data.custom_cls.path=${data_cls_path} \
    data.custom_cls.name=CustomRLHFDataset \
    custom_reward_function.path=${data_cls_path} \
    custom_reward_function.name=compute_score \
    actor_rollout_ref.model.path=$model_path \
    actor_rollout_ref.model.use_remove_padding=True \
    actor_rollout_ref.model.enable_gradient_checkpointing=True \
    actor_rollout_ref.actor.use_kl_loss=$use_kl_loss \
    actor_rollout_ref.actor.kl_loss_coef=$kl_loss_coef \
    actor_rollout_ref.actor.clip_ratio_low=$clip_ratio_low \
    actor_rollout_ref.actor.clip_ratio_high=$clip_ratio_high \
    actor_rollout_ref.actor.clip_ratio_c=10.0 \
    actor_rollout_ref.actor.optim.lr=$actor_lr \
    actor_rollout_ref.actor.use_dynamic_bsz=True \
    actor_rollout_ref.actor.ppo_mini_batch_size=$ppo_mini_batch_size \
    actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=$ppo_micro_batch_size_per_gpu \
    actor_rollout_ref.actor.ppo_max_token_len_per_gpu=$actor_max_token_len_per_gpu \
    actor_rollout_ref.actor.ulysses_sequence_parallel_size=$train_sp \
    actor_rollout_ref.actor.fsdp_config.param_offload=$offload \
    actor_rollout_ref.actor.fsdp_config.optimizer_offload=$offload \
    actor_rollout_ref.ref.log_prob_max_token_len_per_gpu=$log_prob_max_token_len_per_gpu \
    actor_rollout_ref.rollout.name=sglang \
    actor_rollout_ref.rollout.mode=async \
    actor_rollout_ref.rollout.tensor_model_parallel_size=$infer_tp \
    actor_rollout_ref.rollout.multi_turn.enable=True \
    actor_rollout_ref.rollout.multi_turn.max_user_turns=$max_turns \
    actor_rollout_ref.rollout.multi_turn.max_assistant_turns=$max_turns \
    actor_rollout_ref.rollout.multi_turn.max_parallel_calls=1 \
    actor_rollout_ref.rollout.multi_turn.tool_config_path=$tool_config_path \
    actor_rollout_ref.rollout.multi_turn.format=hermes \
    actor_rollout_ref.rollout.gpu_memory_utilization=${gpu_memory_utilization} \
    actor_rollout_ref.rollout.n=$n_resp_per_prompt \
    actor_rollout_ref.rollout.val_kwargs.top_p=0.9 \
    actor_rollout_ref.rollout.val_kwargs.temperature=0.9 \
    actor_rollout_ref.rollout.val_kwargs.n=$n_resp_per_prompt_val \
    actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu=128 \
    actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu=128 \
    trainer.logger=['console','tensorboard'] \
    trainer.project_name=$project_name \
    trainer.experiment_name=$experiment_name \
    trainer.n_gpus_per_node=${num_gpus} \
    trainer.val_before_train=False \
    trainer.log_val_generations=${log_val_generations} \
    trainer.nnodes=1 \
    trainer.save_freq=${save_step} \
    trainer.default_local_dir=$default_local_dir \
    trainer.test_freq=${save_step} \
    trainer.total_epochs=${train_epoch} $@
