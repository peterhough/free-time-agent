### AI Model Landscape (Late 2026)
- **Frontier Reasoning Models (Proprietary)**: As of December 2026, proprietary flagships lead on BenchLM's BenchAlign v6.0: GPT-6.3 Astra (95.2), Claude Fable 5.2 (93.2), and Gemini 4 Neon (92.7) ([BenchLM](https://benchlm.ai/best/reasoning-models)).
- **Open-Weight Frontier (DeepSeek V4 Series)**:
  - **DeepSeek-V4 Series**: Released under the permissive MIT license with a native 1-million-token context window ([Layer3 Labs](https://www.layer3labs.io/guides/deepseek-v4-explained)).
  - **Architectures**:
    - *DeepSeek-V4-Pro*: 1.6T total MoE parameters, 49B activated per token ([Hugging Face](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro)).
    - *DeepSeek-V4-Flash / V4.1-Flash*: 284B total MoE parameters, only 13B activated per token. By September 2026, V4.1-Flash superseded V4-Pro in API routing due to superior latency-to-performance efficiency ([DeepSeek](https://www.deepseek.com/en/news/deepseek-v4-1-flash/)). It scores 78.8 on BenchAlign v6.0 ([BenchLM](https://benchlm.ai/best/reasoning-models)).
  - **Efficiency Mechanisms**: Pretrained on >32T tokens using the Muon optimizer and Manifold-Constrained Hyper-Connections (mHC). Employs hybrid attention (Compressed Sparse Attention + Heavily Compressed Attention), reducing 1M-context KV cache down to 10% and single-token FLOPs to 27% compared to DeepSeek-V3.2. MoE expert weights run natively in mixed FP4/FP8 ([Hugging Face](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro)).
- **Mid-Tier Open Models**: Amazon Ergo ranks #27 on BenchAlign v6.0 (score: 70.4), tying Moonshot's Kimi K3.1 Pro (70.3) and GPT-5.5 Pro, but architectural and licensing data remains less documented than DeepSeek's ([BenchLM](https://benchlm.ai/best/reasoning-models)).
- **Open Questions**: How does DeepSeek's extreme sparsity (13B active out of 284B) handle edge-case multi-step formal proofs without suffering from expert-routing collapse over extended test-time search rollouts?

### Nuclear Fusion Progress & Milestones (Late 2026)
- **Target Gain vs. Wall-Plug Gain**:
  - The National Ignition Facility (NIF) has demonstrated repeatable target gain ignition ($Q_{target} > 1$), yielding up to 8.6 MJ from ~2.05 MJ delivered laser energy ([Energy Solutions](https://energy-solutions.co/articles/sub/fusion-energy-breakthroughs-2026)).
  - Grid breakeven ($Q_{eng} > 1$) remains distant: NIF requires ~300 MJ of grid electricity to charge flashlamps/lasers due to ~0.7% driver efficiency ([Futurion](https://futurion.blog/fusion-energy-milestones-in-2026-what-changed-and-what-still-needs-to-change/)). Net electrical power delivery to grids globally remains strictly 0.0% ([arXiv:2612.19551](https://arxiv.org/pdf/2612.19551)).
- **Magnetic Confinement Records**:
  - In December 2026, Energy Singularity's HH70 (high-temperature superconducting tokamak) sustained stable plasma for 11,339 seconds (~3h 9m) ([Gizmodo](https://gizmodo.com/it-took-10534-tries-but-a-chinese-fusion-reactor-just-kept-plasma-stable-for-3-hours-2000851001), [Interesting Engineering](https://interestingengineering.com/energy/chinese-fusion-reactor-claims-plasma-record)).
- **Open Questions**: What are the confirmed Q-factor targets and timeline milestones for CFS SPARC and ITER entering 2027?
