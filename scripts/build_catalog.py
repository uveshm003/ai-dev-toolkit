"""Build the browser catalog from the guide and its editorial card summaries."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "README.md"
OUTPUT = ROOT / "docs" / "catalog.js"

# Order the first screen around the guide's top picks. Titles match README entries.
SUMMARIES = {
    "Superpowers": "Turn a feature request into a spec, a plan and a test-driven implementation.",
    "Karpathy Guidelines": "Give your agent four standing rules for making small, verifiable changes.",
    "Matt Pocock's Skills": "Call on test-driven development, debugging and spec writing when you need them.",
    "Context7": "Pull documentation and examples for the library version your project actually uses.",
    "GSD Core": "Break a project into milestones and start each implementation task with fresh context.",
    "Spec Kit": "Carry a feature from its specification through tasks, implementation and verification.",
    "Impeccable": "Critique a screen, refine its typography and give your agent specific design directions.",
    "Humanizer": "Edit repetitive phrasing and other AI writing habits while preserving the author's meaning.",
    "SkillSpector": "Inspect a skill before giving it access to your development environment.",
    "TokenEconomizer": "Reduce repeated context costs when an agent returns to a familiar repository.",
    "gstack": "Bring product, engineering, design and QA perspectives into one development workflow.",
    "BMAD Method": "Create product briefs, architecture and implementation plans sized to the project.",
    "SuperClaude": "Add specialist commands and behavioral modes to Claude Code.",
    "wshobson/agents": "Choose specialist agents and plugins for the languages and tasks in your project.",
    "Leo's Claude Starter": "See how one developer keeps skills, hooks and rules in sync across repositories.",
    "Elephant-Goldfish Model": "Give spec reviewers fresh context so they can spot assumptions the author missed.",
    "OpenSpec": "Agree on a change proposal before modifying an existing codebase.",
    "Task Master": "Break project requirements into tasks an agent can work through individually.",
    "Spec Kitty": "Keep multiple contributors working against a shared spec and project charter.",
    "Ponytail": "Steer a coding agent toward the smallest change that solves the problem.",
    "Modern Web Guidance": "Give agents examples of modern browser APIs when implementing web features.",
    "Anthropic Skills": "Explore Anthropic's example skills for testing web apps and working with documents.",
    "claude-mem": "Carry a short index of project decisions and observations into the next session.",
    "Graphify": "Query relationships across code, documentation, schemas and configuration.",
    "Serena": "Find and edit code by symbol when a change spans a large repository.",
    "Repomix": "Package repository contents into one file that an agent or chat can read.",
    "Taste Skill": "Guide UI work with visual references and inspect the result in a browser.",
    "Hallmark": "Review UI choices with a design skill and its companion linter.",
    "Emil Kowalski's Skills": "Refine interface motion, easing and the small details of an interaction.",
    "Astryx": "Build React interfaces with Meta's agent-readable component system.",
    "Chrome DevTools for Agents": "Inspect console messages, network traffic and performance traces in a live browser.",
    "Playwright CLI": "Drive a browser from the terminal to reproduce and check a UI interaction.",
    "Playwright MCP": "Let an agent navigate and interact with a page through its accessibility tree.",
    "Claude Code Action": "Request code reviews and implementation help inside GitHub issues and pull requests.",
    "Open Code Review": "Group related changes and send them through an automated code review.",
    "Plannotator": "Highlight a line in an agent's plan or diff and send feedback from the browser.",
    "GitHub MCP Server": "Give an agent access to repository issues, pull requests and CI run information.",
    "Claude Code Security Review": "Check changed files for security issues and surface findings during PR review.",
    "Cloudflare Security Audit": "Organize a defensive code audit and collect verified findings for remediation.",
    "Vercel Agent Skills": "Review web interface guidelines and track opportunities to improve deployment costs.",
    "Supabase Agent Skills": "Apply Supabase and Postgres practices when working on a database.",
    "HashiCorp Agent Skills": "Use Terraform and Packer guidance when editing infrastructure definitions.",
    "AX (Agent Executor)": "Describe sandboxed agent workloads and run them on Kubernetes.",
    "ccusage": "Read local agent logs to see token usage and cost by day, month or session.",
    "Visual Explainer": "Turn an architecture explanation, plan or diff review into a browsable HTML page.",
    "Diagram Design": "Explain a system with a self-contained HTML and SVG diagram.",
    "Anatomy": "Explore how a machine or system fits together with an interactive illustration.",
    "/brag": "Turn a finished project into a short launch video with motion, music and copy.",
    "Marketing Skills": "Bring copywriting, search and growth workflows into your writing session.",
    "Anthropic Document Skills": "Create and edit Word, PowerPoint, Excel and PDF files from an agent.",
    "Flutter Agent Plugins": "Work on widget tests, responsive layouts and architecture in a Flutter app.",
    "Dart Skills": "Bring the Dart team's language guidance into your agent's workflow.",
    "Expo Skills": "Build, debug, upgrade and deploy Expo and React Native apps.",
    "Marionette MCP": "Inspect a running Flutter app, tap through flows and read logs from the agent.",
    "career-ops": "Track roles, tailor a résumé and prepare for interviews in one job-search workflow.",
    "LearnHarness": "Study with a tutor that tracks your understanding across sessions.",
    "autoresearch": "Run small training experiments and keep changes that improve validation results.",
    "LLM Council": "Have several models answer a question and review one another's responses.",
    "rendergit": "Read a repository as one HTML page or give its text view to a language model.",
    "reader3": "Read an EPUB chapter by chapter with a language model alongside you.",
    "nn-zero-to-hero": "Work through a video course that builds neural networks from scratch.",
}

def slug(title):
    return re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")

def build():
    sections = re.split(r"^## (.+)$", GUIDE.read_text(), flags=re.M)
    entries = {}
    for title, body in zip(sections[1::2], sections[2::2]):
        stage = re.sub(r"^\d+\. ", "", title)
        if "Karpathy" in title:
            stage = "Karpathy collection"
        headings = re.split(r"^### (.+)$", body, flags=re.M)
        for name, detail in zip(headings[1::2], headings[2::2]):
            if name not in SUMMARIES:
                continue
            repo = re.match(r"\s*\[[^\]]+\]\((https://github\.com/[^)]+)\)", detail)
            if not repo:
                raise ValueError(f"Missing repository for {name}")
            tags = next((line for line in detail.splitlines() if line.startswith(("🤖", "🏢", "🔑", "Desktop app"))), "")
            entries[name] = (stage, slug(name), repo[1], tags, "🏢" in tags)
        for publisher, name, repo in re.findall(r"^\| (🏢 )?\[([^\]]+)\]\((https://github\.com/[^)]+)\)", body, re.M):
            if name not in SUMMARIES:
                continue
            anchor = "-andrej-karpathy" if stage == "Karpathy collection" else slug(title)
            if name == "nn-zero-to-hero":
                anchor = "learn-how-llms-actually-work"
            section_wide_skills = "All 🏢, all install with" in body
            tags = "any skills agent" if section_wide_skills else ""
            entries[name] = (stage, anchor, repo, tags, bool(publisher) or section_wide_skills)
    data = []
    for name, summary in SUMMARIES.items():
        stage, anchor, repo, tags, official = entries[name]
        data.append(dict(id=slug(name), name=name, stage=stage, anchor=anchor,
                         repo=repo, tags=tags, official=official, summary=summary))
    return "// Generated by scripts/build_catalog.py\nconst catalog = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report a stale catalog without writing")
    if parser.parse_args().check:
        if not OUTPUT.exists() or OUTPUT.read_text() != build():
            raise SystemExit("Rebuild the catalog with python3 scripts/build_catalog.py")
    else:
        OUTPUT.write_text(build())
