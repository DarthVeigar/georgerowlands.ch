I'm an MSc Computer Science student at **ETH Zurich** (Machine Intelligence, with a minor in Theoretical Computer Science) and a part-time **AI Researcher at FHNW**. I've been writing code since 2016, starting as a software engineering apprentice in payments at UBS.

I'm interested in all of **machine learning**, from linear classifiers, regression and decision trees to transformers, linear attention, autoencoders and diffusion models, and in the systems needed to train large models. I also love **algorithms**, especially dynamic programming, greedy algorithms, graph algorithms, and linear and integer programming. At heart, I'm still a **software engineer** who cares about clean, simple code and good tooling.

You can find me on [GitHub](https://github.com/DarthVeigar), [LinkedIn](https://www.linkedin.com/in/georgerowlands/) and [Google Scholar](https://scholar.google.com/citations?user=_NDsCqkAAAAJ&hl=en), or read my [CV](https://drive.google.com/file/d/1XrjAkhS9-MWsq9aHrNv8hpWJxQ8eJnYB/view?usp=sharing).

## Projects

### Linear Attention Architectures

*ETH Zurich, 2026* · [paper](https://arxiv.org/abs/2607.07953) · [poster](https://drive.google.com/file/d/1blnN2WfFoR06kL0Vyya7CD7R9MilW4v8/view?usp=sharing)

DeltaNet, Gated DeltaNet, Kimi Delta Attention and Gated DeltaNet-2 compared with softmax attention at up to 3B parameters and 60B tokens, supervised by Imanol Schlag. I implemented Triton kernels and proposed new cross-layer routing (CLER and CLVR), with CLVR lowering the validation loss.

### What Gradient Descent Misses

*Coming soon*

Looped transformers and weight programming.

### FHNW AI Tutor

*FHNW, 2023 to 2026* · [poster](https://drive.google.com/file/d/1wtuqhCQ-1iXIdfQQLf-n9InTCPfIa4l6/view?usp=sharing)

An AI tutor for FHNW students, grown from text-only retrieval into a production multimodal RAG system over 2k+ course sources (Docling, VLM descriptions of images and tables, hybrid retrieval, vLLM). It answers 15.7% more questions correctly than text-only RAG, and 40.5% more than GPT-5 with web search. Presented as a poster at SwissText 2026 and in workshops at SwissText 2025 and SDS 2024.

### Efficient Training and Serving of an 8B LLM

*ETH Zurich, 2026*

Pretraining an 8B model with Megatron-LM on 32 GH200 GPUs. My part was training throughput: FP8 training and fused attention kernels gave a 77% speedup, and with it a lower loss in the same time budget, and AdamW was compared with Muon. The team also extended the context 1.4 to 1.5× with TurboQuant KV-cache compression and tried hybrid Mamba and attention stacks.

### Open Cloth

*ETH Zurich, 2026*

Teaching an SO-101 robot arm to fold towels with a diffusion policy, trained from teleoperated demonstrations and improved with DAgger.

### Dinosaurs Sinking in the Deep End

*ETH Zurich, 2026*

Monocular depth estimation with a frozen DINOv3 encoder and DPT, UNet++ and MLP decoders, compared against Depth Anything V2 and V3. Pseudo labels from Depth Anything V2 gave our best model, and a mask-aware decoder with FiLM conditioning and an edge alignment loss aimed at sharper depth edges.

### Incident Manager for RFO Baden

*FHNW, 2023*

Brought the regional emergency command staff from whiteboards and paper forms into the digital age, coordinating police, fire, ambulance and civil protection in disasters and major events.

## Experience

### FHNW

*AI Researcher (part-time), Windisch, May 2023 to present*

- Built the FHNW AI Tutor and took it from text-only retrieval to production multimodal RAG.

### UBS

*Software Engineer Apprentice (EFZ), Payments, Zurich, Aug. 2016 to Aug. 2020*

- Payments software in Java (Spring, JUnit), React and Redux, C++ and MySQL, with Scrum and TDD.
- UBS talent group, SwissSkills national finalist (top 25 in Switzerland), Best IPA 2020 award for the final project, and graduated im Rang (top-ranked honours in the Canton of Zurich).

### Hubbers (ICT Route2China)

*Software Developer Intern, Shanghai, Sep. to Oct. 2019*

- One of 20 ICT apprentices selected to represent Switzerland, working on site at a Shanghai start-up.

## Education

### ETH Zurich

*MSc Computer Science, Machine Intelligence (minor: Theoretical Computer Science), Aug. 2024 to Aug. 2027*

- LLMs, Large-Scale AI Engineering, Advanced Machine Learning, Advanced Algorithms, Probabilistic AI, Deep Learning, Computer Vision, Robot Learning, Computational Intelligence Lab.

### University of Applied Sciences Northwestern Switzerland (FHNW)

*BSc Computer Science, with an additional certificate in Data Science, Sep. 2020 to Feb. 2024*

- Machine Learning, Natural Language Processing and Probability, Simulation and Agents, Parallel Computing, Efficient Algorithms, Cloud Computing, Distributed Systems.
- Bachelor thesis: a Swiss–Indian SME matchmaking platform, comparing retrieval systems for B2B trading.

### Seoul National University

*Exchange semester, Computer Science, Aug. 2022 to Feb. 2023*

- Classical and deep computer vision (SIFT, object detection, NeRF), efficient on-device AI (pruning, quantization), and large-scale data and graph mining (LSH, data streams, PageRank).

## Teaching

I've taught the Programming in Python course at FHNW and supported its Natural Language Processing course. I also created and ran the hands-on [Cleantech RAG](https://github.com/DarthVeigar/Cleantech-RAG) workshop at SwissText and SDS. At the I4DS journal club, I've led sessions on Segment Anything, decision models, graph neural networks, and efficient ML such as quantization and pruning.

## Beyond work

I run my own infrastructure. At home, a TrueNAS server runs Jellyfin and Immich, amongst other things. In the cloud, a Hetzner server hosts this digital garden and the modded Minecraft servers I build for friends.

My hobbies include anything football related, gaming, anime, movies, travelling and reading, as well as playing around with code and my servers.
