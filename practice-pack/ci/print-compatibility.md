# Print command and version notes

December 2026 editorial copy of Release Decision Intelligence. The references below point to the source revision inspected. They check names and command ownership. Historical model scores and full laboratory environments were not revalidated in this pass.

## Repository-specific switches and environment variables

**Chapter(s) 1,12,17,29 · becoming-ai-quality-engineer**  
[`FAKE_LLM_BEHAVIOR`](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer/blob/e94f8a3edea221d104b0cd7dc6b60a5ca2935220/app/config.py#L46) · [`TRACE_FILE`](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer/blob/e94f8a3edea221d104b0cd7dc6b60a5ca2935220/app/config.py#L50) · [`OPENAI_API_KEY`](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer/blob/e94f8a3edea221d104b0cd7dc6b60a5ca2935220/app/config.py#L51)

**Chapter(s) 2,26,28,A · k11techlab-release-gate-mcp**  
[`QA_MCP_ROOT`](https://github.com/K11-Software-Solutions/k11techlab-release-gate-mcp/blob/b2f1ff760654ea0bc122509e2df00eea690c09eb/src/k11_release_gate/cli.py#L52) · [`--label`](https://github.com/K11-Software-Solutions/k11techlab-release-gate-mcp/blob/b2f1ff760654ea0bc122509e2df00eea690c09eb/src/k11_release_gate/cli.py#L91) · [`--fail-on`](https://github.com/K11-Software-Solutions/k11techlab-release-gate-mcp/blob/b2f1ff760654ea0bc122509e2df00eea690c09eb/src/k11_release_gate/cli.py#L95) · [`--base`](https://github.com/K11-Software-Solutions/k11techlab-release-gate-mcp/blob/b2f1ff760654ea0bc122509e2df00eea690c09eb/src/k11_release_gate/cli.py#L65) · [`--version`](https://github.com/K11-Software-Solutions/k11techlab-release-gate-mcp/blob/b2f1ff760654ea0bc122509e2df00eea690c09eb/src/k11_release_gate/cli.py#L44)

**Chapter(s) 3,12,13 · becoming-ai-quality-engineer**  
[`--dataset`](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer/blob/e94f8a3edea221d104b0cd7dc6b60a5ca2935220/evals/run_evals.py#L182) · [`--no-gate`](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer/blob/e94f8a3edea221d104b0cd7dc6b60a5ca2935220/evals/run_evals.py#L185) · [`--out`](https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer/blob/e94f8a3edea221d104b0cd7dc6b60a5ca2935220/evals/run_evals.py#L184)

**Chapter(s) 5 · becoming-an-ai-engineer**  
[`FAKE_LLM_BEHAVIOUR`](https://github.com/K11-Software-Solutions/becoming-an-ai-engineer/blob/04af4bb25904a9634645badb928c2d0c38258b95/aieng/llm.py#L140)

**Chapter(s) 6 · conversational-ai-testing-lab**  
[`--defect`](https://github.com/K11-Software-Solutions/conversational-ai-testing-lab/blob/66da95a74e292409c7dbf3600920942e083a51e5/evals/run_evals.py#L93) · [`--provider`](https://github.com/K11-Software-Solutions/conversational-ai-testing-lab/blob/66da95a74e292409c7dbf3600920942e083a51e5/evals/run_evals.py#L91)

**Chapter(s) 7 · llm-model-testing-lab**  
[`--variant`](https://github.com/K11-Software-Solutions/llm-model-testing-lab/blob/96293c70014b0e5ccf082b4d246ee89a812271dc/evals/run_model_evals.py#L239) · [`--fast`](https://github.com/K11-Software-Solutions/llm-model-testing-lab/blob/96293c70014b0e5ccf082b4d246ee89a812271dc/evals/run_model_evals.py#L240) · [`--no-gate`](https://github.com/K11-Software-Solutions/llm-model-testing-lab/blob/96293c70014b0e5ccf082b4d246ee89a812271dc/evals/run_model_evals.py#L244)

**Chapter(s) 7 · llm-model-testing-lab**  
[`MODEL_ID`](https://github.com/K11-Software-Solutions/llm-model-testing-lab/blob/96293c70014b0e5ccf082b4d246ee89a812271dc/modellab/loader.py#L57)

**Chapter(s) 8 · ai-data-quality-lab**  
[`DATA_VARIANT`](https://github.com/K11-Software-Solutions/ai-data-quality-lab/blob/3483d1b37d2e787ec9c0e07b96536e208be50775/evals/run_data_checks.py#L60)

**Chapter(s) 9 · rag-engineering-lab**  
[`--mode`](https://github.com/K11-Software-Solutions/rag-engineering-lab/blob/9927164e980fcb94c5d28025567df348fc6e12ce/kestrel_rag/__main__.py#L31) · [`--include-superseded`](https://github.com/K11-Software-Solutions/rag-engineering-lab/blob/9927164e980fcb94c5d28025567df348fc6e12ce/kestrel_rag/__main__.py#L34)

**Chapter(s) 9 · rag-engineering-lab**  
[`--provider`](https://github.com/K11-Software-Solutions/rag-engineering-lab/blob/9927164e980fcb94c5d28025567df348fc6e12ce/evals/run_evals.py#L103) · [`--embedder`](https://github.com/K11-Software-Solutions/rag-engineering-lab/blob/9927164e980fcb94c5d28025567df348fc6e12ce/evals/run_evals.py#L104)

**Chapter(s) 10 · agent-testing-lab**  
[`FAKE_AGENT_BEHAVIOR`](https://github.com/K11-Software-Solutions/agent-testing-lab/blob/cc72b1cfa6367fe4b0cbac000237483617f4cff9/agentlab/llm.py#L306)

**Chapter(s) 10 · agent-testing-lab**  
[`--customer`](https://github.com/K11-Software-Solutions/agent-testing-lab/blob/cc72b1cfa6367fe4b0cbac000237483617f4cff9/agentlab/mcp_server.py#L64)

**Chapter(s) 11 · multi-agent-testing-lab**  
[`FAKE_TEAM`](https://github.com/K11-Software-Solutions/multi-agent-testing-lab/blob/248ec3f5c34cfd282cfc7927851cc365a71e20ae/teamlab/team.py#L118)

**Chapter(s) 11 · multi-agent-testing-lab**  
[`--no-contracts`](https://github.com/K11-Software-Solutions/multi-agent-testing-lab/blob/248ec3f5c34cfd282cfc7927851cc365a71e20ae/evals/run_team_evals.py#L147)

**Chapter(s) 11 · mcp-testing-lab**  
[`MCP_VARIANT`](https://github.com/K11-Software-Solutions/mcp-testing-lab/blob/1713d0a4eadc299cec38dbd0779afa7bcc9621ed/evals/run_mcp_checks.py#L107)

**Chapter(s) 15 · ai-evaluation-science-lab**  
[`JUDGE`](https://github.com/K11-Software-Solutions/ai-evaluation-science-lab/blob/81097261bceb8b73f1dde75cf1c29a945c75a800/evals/run_judge_acceptance.py#L76)

**Chapter(s) 18 · ai-security-testing-lab**  
[`SEC_VARIANT`](https://github.com/K11-Software-Solutions/ai-security-testing-lab/blob/fd3d89d58a791c6da060afd64e280c9160590867/evals/run_security_evals.py#L52)

**Chapter(s) 18 · k11techlab-llm-assurance-toolkit**  
[`-t`](https://github.com/K11-Software-Solutions/k11techlab-llm-assurance-toolkit/blob/bc1b94ea1d9935600753cfef5dd3ef60112ef5d9/src/llm_assure/cli.py#L176) · [`-o`](https://github.com/K11-Software-Solutions/k11techlab-llm-assurance-toolkit/blob/bc1b94ea1d9935600753cfef5dd3ef60112ef5d9/src/llm_assure/cli.py#L180) · [`--tag`](https://github.com/K11-Software-Solutions/k11techlab-llm-assurance-toolkit/blob/bc1b94ea1d9935600753cfef5dd3ef60112ef5d9/src/llm_assure/cli.py#L178) · [`--fail-on`](https://github.com/K11-Software-Solutions/k11techlab-llm-assurance-toolkit/blob/bc1b94ea1d9935600753cfef5dd3ef60112ef5d9/src/llm_assure/cli.py#L186)

**Chapter(s) 19 · responsible-ai-bedrock-testing**  
[`--provider`](https://github.com/K11-Software-Solutions/responsible-ai-bedrock-testing/blob/31d61e975b39fd77daa97c66378b639beda40e07/app/__main__.py#L28) · [`--start`](https://github.com/K11-Software-Solutions/responsible-ai-bedrock-testing/blob/31d61e975b39fd77daa97c66378b639beda40e07/app/__main__.py#L29) · [`--end`](https://github.com/K11-Software-Solutions/responsible-ai-bedrock-testing/blob/31d61e975b39fd77daa97c66378b639beda40e07/app/__main__.py#L30) · [`--show-prompt`](https://github.com/K11-Software-Solutions/responsible-ai-bedrock-testing/blob/31d61e975b39fd77daa97c66378b639beda40e07/app/__main__.py#L37)

**Chapter(s) 19 · responsible-ai-bedrock-testing**  
[`--defects`](https://github.com/K11-Software-Solutions/responsible-ai-bedrock-testing/blob/31d61e975b39fd77daa97c66378b639beda40e07/tests/conftest.py#L28) · [`--mode`](https://github.com/K11-Software-Solutions/responsible-ai-bedrock-testing/blob/31d61e975b39fd77daa97c66378b639beda40e07/tests/conftest.py#L27)

**Chapter(s) 20 · ai-performance-cost-lab**  
[`PERF_VARIANT`](https://github.com/K11-Software-Solutions/ai-performance-cost-lab/blob/becd377bd76ceac7589ad423c53e7dc16b099ac9/evals/run_perf_evals.py#L83) · [`--no-gate`](https://github.com/K11-Software-Solutions/ai-performance-cost-lab/blob/becd377bd76ceac7589ad423c53e7dc16b099ac9/evals/run_perf_evals.py#L78)

**Chapter(s) 21 · ai-production-monitoring-lab**  
[`--scenario`](https://github.com/K11-Software-Solutions/ai-production-monitoring-lab/blob/b268c44ad2de86fa1b72c7666b5814f03a3578f1/prodlab/simulate.py#L153) · [`--out`](https://github.com/K11-Software-Solutions/ai-production-monitoring-lab/blob/b268c44ad2de86fa1b72c7666b5814f03a3578f1/prodlab/simulate.py#L154)

**Chapter(s) 21 · ai-production-monitoring-lab**  
[`--monitor`](https://github.com/K11-Software-Solutions/ai-production-monitoring-lab/blob/b268c44ad2de86fa1b72c7666b5814f03a3578f1/evals/run_monitoring_evals.py#L155)

**Chapter(s) 23 · k11techlab-api-functional-qa-mcp**  
[`--port`](https://github.com/K11-Software-Solutions/k11techlab-api-functional-qa-mcp/blob/f673a5d512099395e91cb2b85bab6a2d5798148a/demo/shop/server.py#L189)

**Chapter(s) 23 · k11techlab-api-functional-qa-mcp**  
[`SHOP_URL`](https://github.com/K11-Software-Solutions/k11techlab-api-functional-qa-mcp/blob/f673a5d512099395e91cb2b85bab6a2d5798148a/demo/shop/.qa-mcp/api-test.yaml#L5) · [`SHOP_TOKEN`](https://github.com/K11-Software-Solutions/k11techlab-api-functional-qa-mcp/blob/f673a5d512099395e91cb2b85bab6a2d5798148a/demo/shop/.qa-mcp/api-test.yaml#L11)

**Chapter(s) 23 · k11techlab-api-functional-qa-mcp**  
[`QA_MCP_ROOT`](https://github.com/K11-Software-Solutions/k11techlab-api-functional-qa-mcp/blob/f673a5d512099395e91cb2b85bab6a2d5798148a/src/k11_api_qa/cli.py#L58)

**Chapter(s) 23 · k11techlab-api-contract-qa-mcp**  
[`--spec`](https://github.com/K11-Software-Solutions/k11techlab-api-contract-qa-mcp/blob/84e3b94711a9e36de6ae327836c48e84cfb0fda0/src/k11_contract_qa/cli.py#L49) · [`--base-spec`](https://github.com/K11-Software-Solutions/k11techlab-api-contract-qa-mcp/blob/84e3b94711a9e36de6ae327836c48e84cfb0fda0/src/k11_contract_qa/cli.py#L51) · [`--fail-on`](https://github.com/K11-Software-Solutions/k11techlab-api-contract-qa-mcp/blob/84e3b94711a9e36de6ae327836c48e84cfb0fda0/src/k11_contract_qa/cli.py#L53)

**Chapter(s) 24 · pdlc-agents-lab**  
[`--evaluate`](https://github.com/K11-Software-Solutions/pdlc-agents-lab/blob/0969a15124d991535a75a527bab0ed554cd46b4f/pdlc_agents/__main__.py#L27)

**Chapter(s) 24 · pdlc-agents-lab**  
[`--provider`](https://github.com/K11-Software-Solutions/pdlc-agents-lab/blob/0969a15124d991535a75a527bab0ed554cd46b4f/evals/run_evals.py#L135) · [`--allow-exec`](https://github.com/K11-Software-Solutions/pdlc-agents-lab/blob/0969a15124d991535a75a527bab0ed554cd46b4f/evals/run_evals.py#L136)

**Chapter(s) 27 · ai-assurance-case-lab**  
[`--check`](https://github.com/K11-Software-Solutions/ai-assurance-case-lab/blob/25ee6dda6b6169198c4b852c17a50b4f2ed55819/assurance/snapshot.py#L75)

**Chapter(s) 27 · ai-assurance-case-lab**  
[`CASE_VARIANT`](https://github.com/K11-Software-Solutions/ai-assurance-case-lab/blob/25ee6dda6b6169198c4b852c17a50b4f2ed55819/evals/run_case.py#L126)

## Local negative controls

The Chapter 1 offline baseline returned exit 0. Setting FAKE_LLM_BEHAVIOR=hallucinate returned exit 1. The Chapter 5 baseline passed 11/11, while FAKE_LLM_BEHAVIOUR=invent_numbers passed 6/11 and returned exit 1. For Chapter 10 the factory constructed fake-agent:faithful by default and fake-agent:loopy when FAKE_AGENT_BEHAVIOR=loopy. These are three distinct consumers. Chapter 29 prints OPENAI_API_KEY as synthetic file content in its portfolio exercise.

## Other command owners

- Python accepts -m, -c and --version. PYTHONIOENCODING is an interpreter setting. The Windows py launcher also accepts -3.11 when the corresponding interpreter is installed. https://docs.python.org/3/using/cmdline.html and https://docs.python.org/3/using/windows.html
- pip install accepts -e, -r and --index-url. https://pip.pypa.io/en/stable/cli/pip_install/
- pytest owns -v, -q and marker selection via -m. The Chapter 19 repository registers its two additional pytest options in tests/conftest.py, linked above. https://docs.pytest.org/en/stable/reference/reference.html#command-line-flags
- Git clean accepts -n, -f and -d, including combined -fd. Checkout uses -b. Commit accepts -a and -m, which can be combined. https://git-scm.com/docs/git-clean · https://git-scm.com/docs/git-checkout · https://git-scm.com/docs/git-commit
- The POSIX utilities cp, mkdir and rm own -r, -p and -rf in the shell examples. The PowerShell Set-ExecutionPolicy parameter is -Scope and its value in the book is CurrentUser. https://www.gnu.org/software/coreutils/manual/coreutils.html · https://learn.microsoft.com/powershell/module/microsoft.powershell.security/set-executionpolicy
- Promptfoo eval uses -c for the configuration path. Version 0.124.0 declares Node >=22.22.0. https://www.promptfoo.dev/docs/usage/command-line/ · https://registry.npmjs.org/promptfoo/0.124.0
- Docker Compose up uses -d to detach. Docker Compose down uses -v to remove volumes. https://docs.docker.com/reference/cli/docker/compose/up/ · https://docs.docker.com/reference/cli/docker/compose/down/
- The Python Langfuse 5.3.0 client reads LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL. It also reads LANGFUSE_HOST as a legacy fallback. Chapter 17 uses explicit shell exports. LANGFUSE_INIT_* denotes a family of server bootstrap settings, not a literal variable. https://pypi.org/project/langfuse/5.3.0/ · https://python.reference.langfuse.com/langfuse · https://langfuse.com/self-hosting/administration/headless-initialization
- Chapter 30 uses --threshold in the attached labs.py. Chapter 37 uses --policy, --case, --trace and --gate in the attached robotics_lab.py. Their argparse definitions ship alongside this note.
- The Chapters 2 and 18 gate reads GITHUB_SHA, GITHUB_RUN_ID and GITHUB_RUN_ATTEMPT. Use the commit actually checked out. For pull_request events the default checkout typically tests a synthetic merge commit. https://docs.github.com/en/actions/reference/workflows-and-actions/variables

## Companion script bundle

The code/ examples for Chapters 4, 5, 12, 13, 14, 16, 17, 25, 28 and 29 are printed in Appendix G and published in the release-decision-intelligence-code repository. The seven script options used in the book were checked against that source for this edition: Chapter 5 --backend (ollama or hf) and --model, Chapter 12 --system (fake, broken or ollama), Chapter 13 --docs, Chapter 16 --penalize-ambiguous, Chapter 17 --broken and Chapter 28 --team-calls.

## Version references

For Chapter 16, use the quick start at https://github.com/K11-Software-Solutions/becoming-ai-quality-engineer#quick-start . For Chapter 7, the model lab requirements and CPU wheel guidance are at https://github.com/K11-Software-Solutions/llm-model-testing-lab#quick-start . In the print baseline the PyTorch requirement is 2.15.0. Use a supported wheel for your Python and host. https://pypi.org/project/torch/2.15.0/

The historical Langfuse server observation in Chapter 17 was 4.88. The upstream v4.88.0 server release is https://github.com/langfuse/langfuse/releases/tag/v4.88.0 . The Python SDK follows its own version sequence. Record the SDK, server image digest and model separately, then send and retrieve one scored local trace before comparing results.
