# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A small Python utility (`main.py`) that deletes Cloudinary video assets by `public_id` using the Cloudinary Admin API.

## Setup & Running

This project uses [uv](https://docs.astral.sh/uv/) for dependency management (Python 3.14).

```bash
# Install dependencies
uv sync

# Run the script
uv run main.py
```

## Configuration

The script requires three environment variables — no `.env` file support is built in, set them in the shell:

```
CLOUDINARY_CLOUD_NAME
CLOUDINARY_API_KEY
CLOUDINARY_API_SECRET
```

## How it works

Edit `PUBLIC_IDS` in `main.py` to list the `public_id` values to delete. The script batches them in groups of 100 (Cloudinary's per-call limit), calls `cloudinary.api.delete_resources` with `resource_type="video"` and `invalidate=True` (CDN purge), then prints a summary of deleted vs. failed/not-found assets.
