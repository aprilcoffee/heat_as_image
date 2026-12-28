# "steps" is the diffusion step index: 50 stays close to the camera image, 0 changes it most.
# Entries with "target_temp" show the GPU temperature instead of an image.

# Detailed narrative prompts that tell the thesis story chronologically
PROMPT_PAIRS = [
    # Opening sequence
    # First temperature check
    {
        "display": "GPU_TEMP_MONITOR",
        "target_temp": 75
    },
    {
        "generate": "A Graphic Processing Unit",
        "steps": 50,
        "display": "This is a GPU"
    },
    {
        "generate": "A Graphic Processing Unit",
        "steps": 25,
        "display": "This is also a GPU"
    },
    {
        "generate": "A Graphic Processing Unit from a bird-view perspective.",
        "steps": 10,
        "display": "This is also a GPU"
    },
    {
        "generate": "A computer screen displays Python code: 'from diffusers import DiffusionPipeline, import stable-diffusion-v1-5",
        "steps": 40,
        "display": "Diffusion pipeline dependencies"
    },
    {
        "generate": "Multiple windows open on a desktop showing AI-generated landscapes being processed",
        "steps": 10,
        "display": "Post-generation image analysis"
    },
    {
        "generate": "A student tries to run Stable Diffusion on an outdated laptop, receiving error messages about insufficient VRAM and CUDA compatibility",
        "steps": 25,
        "display": "Insufficient VRAM detected"
    },
    {
        "generate": "Computer screen showing progressive iterations of an image feedback loop, with purple noise patterns becoming increasingly dominant",
        "steps": 0,
        "display": "Pattern analysis"
    },
    {
        "generate": "Researchers examine Hugging Face documentation and code diagrams of the Stable Diffusion pipeline components",
        "steps": 25,
        "display": "System architecture analysis"
    },
    {
        "generate": "Testing interface showing CLIP model scoring different faces: 87% match between Asian face and 'dumpling', 92% match between white face and 'schnitzel'",
        "steps": 0,
        "display": "Semantic analysis report"
    },
    {
        "generate": "Visualization of word embeddings and image features as points in a high-dimensional space, with similar concepts clustering together",
        "steps": 0,
        "display": "Vector space mapping"
    },
    {
        "generate": "Diagram of U-Net architecture showing an image being compressed to 32x32 pixels then reconstructed with preserved details",
        "steps": 40,
        "display": "U-Net compression ratio: 32x32"
    },
    {
        "generate": "Animation showing pure random noise gradually transforming into a recognizable image through multiple denoising steps",
        "steps": 10,
        "display": "Denoising diffusion process: step n of 1000"
    },
    {
        "display": "GPU_TEMP_MONITOR",
        "target_temp": 60
    },
    {
        "generate": "A Graphical Processing Unit",
        "steps": 50,
        "display": "This is a GPU"
    },
    {
        "generate": "A GPU",
        "steps": 25,
        "display": "This is also a GPU"
    },
    {
        "generate": "Close-up of GPU fans spinning rapidly as temperature readout shows 85°C during image generation tasks",
        "steps": 25,
        "display": "GPU thermal analysis in progress"
    },
    {
        "generate": "Mining operation in Spruce Pine, North Carolina extracting high-purity quartz with 99.9999999% purity levels",
        "steps": 0,
        "display": "Silicon source: 99.9999999% pure SiO2"
    },
    {
        "generate": "Industrial facilities in Japan where silicon is formed into perfect ingots and sliced into wafers",
        "steps": 25,
        "display": "Wafer fabrication process initialized"
    },
    {
        "generate": "Workers in white clean-room suits with full face coverage handling silicon wafers with specialized tools under yellow light",
        "steps": 0,
        "display": "Clean room protocol"
    },
    {
        "generate": "Massive ASML EUV lithography machine with complex optics shooting 13.5nm wavelength light to print circuits",
        "steps": 25,
        "display": "EUV lithography=13.5nm"
    },
    {
        "generate": "Aerial view of TSMC's massive fabrication plants in Hsinchu Science Park, Taiwan",
        "steps": 10,
        "display": "Semiconductor fab"
    },
    {
        "generate": "A Graphic Processing Unit",
        "steps": 50,
        "display": "This is a GPU"
    },
    {
        "generate": "A Graphic Processing Unit",
        "steps": 25,
        "display": "This is also a GPU"
    },
    {
        "generate": "Water trucks delivering supplies to TSMC during Taiwan's 2021 drought while surrounding farmland appears dry",
        "steps": 50,
        "display": "Resource allocation: H2O priority override"
    },
    {
        "generate": "A high-end GPU running at maximum capacity, fans spinning rapidly to dissipate heat",
        "steps": 25,
        "display": "GPU thermal management active"
    },
    {
        "generate": "A GPU running at maximum capacity, fans spinning rapidly to dissipate heat",
        "steps": 0,
        "display": "thermal management active"
    },
    {
        "display": "GPU_TEMP_MONITOR",
        "target_temp": 50
    },
    {
        "generate": "A GPU",
        "steps": 0,
        "display": "This is also a GPU"
    },
    {
        "generate": "Map showing strategic position with overlay of semiconductor supply routes and military tensions",
        "steps": 25,
        "display": "Supply chain topology analysis"
    },
    {
        "generate": "NVIDIA CEO Jensen Huang meeting with TSMC founder Morris Chang, sharing tofu pudding as a symbolic gesture",
        "steps": 40,
        "display": "Strategic partnership"
    },
    {
        "generate": "Industrial furnaces at The Quartz Corp and Covia Corp facilities purify silicon to 99.9999999% purity levels through multiple refinement processes",
        "steps": 10,
        "display": "The purest material on Earth"
    },
    {
        "display": "GPU_TEMP_MONITOR",
        "target_temp": 40
    },
    {
        "generate": "Social media feed showing multiple AI-generated images in Studio Ghibli style based on personal photos",
        "steps": 0,
        "display": "Style transfer algorithm"
    },
    {
        "generate": "Exhibition showing artworks addressing semiconductor production through installations",
        "steps": 25,
        "display": "Hardware visualization protocol"
    },
    {
        "generate": "A Taiwanese artist standing between silicon wafers and screens, touching both physical and digital elements of AI",
        "steps": 10,
        "display": "Interface: human-silicon interaction"
    },
    {
        "generate": "Laptop with fan running, generating subtle heat waves while displaying both code and images on screen",
        "steps": 0,
        "display": "Thermal output monitoring system"
    },
    {
        "display": "GPU_TEMP_MONITOR",
        "target_temp": 50
    },
    {
        "generate": "A GPU",
        "steps": 25,
        "display": "This is also a GPU"
    },
    {
        "generate": "A computer GPU",
        "steps": 10,
        "display": "This is also a GPU"
    },
    {
        "generate": "Automated polishing machines smooth silicon wafers to atomic-level flatness in ultra-clean manufacturing environments",
        "steps": 10,
        "display": "Polishing wafers to mirror-perfect surfaces"
    },
    {
        "generate": "NVIDIA engineers designing GPU architecture layouts on computer screens, creating the blueprint for RTX 4090 chips",
        "steps": 0,
        "display": "NVIDIA designs the GPU architecture but doesn't manufacture"
    },
    {
        "generate": "Chemical etching and deposition processes adding multiple layers to create three-dimensional transistor structures",
        "steps": 0,
        "display": "Building 3D transistor structures through hundreds of process steps"
    },
    {
        "generate": "Automated testing equipment checking each GPU die for functionality before packaging",
        "steps": 10,
        "display": "Testing billions of transistors for defects"
    },
    {
        "generate": "GPU dies being cut from wafers and sorted - functional chips separated from defective ones",
        "steps": 40,
        "display": "Yield sorting determines which chips pass quality control"
    },
    {
        "generate": "Completed GPU chips being shipped from Taiwan to graphics card manufacturers worldwide",
        "steps": 10,
        "display": "Global distribution of finished semiconductors"
    },
    {
        "generate": "ASUS, MSI, and EVGA facilities installing GPU chips onto circuit boards with power connectors and cooling systems",
        "steps": 25,
        "display": "Graphics card manufacturers"
    },
    {
        "display": "GPU_TEMP_MONITOR",
        "target_temp": 60
    },
    {
        "generate": "A GPU",
        "steps": 25,
        "display": "This is also a GPU"
    },
    {
        "generate": "A computer GPU",
        "steps": 40,
        "display": "This is also a GPU"
    },
    {
        "generate": "Shipping containers loaded with thousands of graphics cards departing Asian ports for global distribution",
        "steps": 10,
        "display": "Global supply chain delivers GPUs to end users"
    },
    {
        "generate": "Consumer unboxing an RTX 4090 graphics card and installing it into a PC for AI image generation work",
        "steps": 25,
        "display": "From Spruce Pine sand to AI artist's workstation"
    },
    {
        "generate": "The installed RTX 4090 running Stable Diffusion code, generating heat as it processes the same seven lines of code from the thesis beginning",
        "steps": 25,
        "display": "The circle completes: Sand becomes heat through computation"
    }
]
