"""App configuration: categories, colors, API endpoints, constants."""

CATEGORIES = {
    "news": {
        "name": "AI News",
        "name_cn": "每日资讯",
        "color": "#3B82F6",
        "gradient": "linear-gradient(135deg, #3B82F6, #2563EB)",
        "icon": "📰",
        "description": "Latest AI industry news, breakthroughs, and tech trends.",
    },
    "vibecoding": {
        "name": "Vibecoding",
        "name_cn": "氛围编程",
        "color": "#8B5CF6",
        "gradient": "linear-gradient(135deg, #8B5CF6, #7C3AED)",
        "icon": "🎨",
        "description": "Showcasing impressive vibe-coding projects from the community.",
    },
    "tutorials": {
        "name": "Quick Learn",
        "name_cn": "快速上手",
        "color": "#10B981",
        "gradient": "linear-gradient(135deg, #10B981, #059669)",
        "icon": "📖",
        "description": "Hands-on AI projects you can learn and build in hours.",
    },
    "creative": {
        "name": "Creative",
        "name_cn": "灵感创意",
        "color": "#F97316",
        "gradient": "linear-gradient(135deg, #F97316, #EA580C)",
        "icon": "✨",
        "description": "AI art, design, and creative coding for aesthetic inspiration.",
    },
}

# API endpoints (all free, no keys required)
HN_TOP_STORIES = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{}.json"

REDDIT_BASE = "https://www.reddit.com/r"
REDDIT_SUBREDDITS = ["MachineLearning", "artificial", "LocalLLaMA", "StableDiffusion", "aipromptprogramming"]

GITHUB_SEARCH = "https://api.github.com/search/repositories"
GITHUB_QUERIES = [
    ("vibe-coding OR ai-coding OR claude-code", "vibecoding"),
    ("cursor-ide OR ai-tool", "vibecoding"),
    ("awesome-ai OR ai-tutorial OR learn-ai", "tutorials"),
    ("generative-art OR creative-coding OR ai-art", "creative"),
]

DEVTO_ARTICLES = "https://dev.to/api/articles"
DEVTO_TAGS = ["ai", "machinelearning", "tutorial", "showdev"]

ARXIV_API = "http://export.arxiv.org/api/query"
ARXIV_QUERIES = [
    ("cat:cs.AI", "news"),
    ("cat:cs.CL", "news"),
    ("cat:cs.CV", "creative"),
    ("cat:cs.GR", "creative"),
]

CACHE_TTL_MINUTES = 30
ARTICLES_PER_PAGE = 12
MAX_ARTICLES_STORE = 5000

AI_KEYWORDS = [
    "ai", "artificial intelligence", "machine learning", "deep learning",
    "llm", "large language model", "gpt", "claude", "gemini", "copilot",
    "transformer", "diffusion", "stable diffusion", "neural network",
    "nlp", "computer vision", "reinforcement learning", "openai",
    "anthropic", "meta ai", "deepmind", "vibe coding", "vibecoding",
    "cursor", "agent", "rag", "fine-tuning", "prompt engineering",
]
