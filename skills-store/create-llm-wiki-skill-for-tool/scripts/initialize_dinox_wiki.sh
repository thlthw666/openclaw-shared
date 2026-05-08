#!/bin/bash
# Initialize DinoX LLM Wiki knowledge base

set -e

BOX_NAME="llm-wiki"

echo "Creating DinoX box: $BOX_NAME"
dinox box create "$BOX_NAME"

echo "Creating core metadata files..."
dinox note create schema.md --box "$BOX_NAME" --tags meta
dinox note create index.md --box "$BOX_NAME" --tags meta
dinox note create log.md --box "$BOX_NAME" --tags meta

echo "✅ DinoX LLM Wiki initialized successfully!"
echo "Box: $BOX_NAME"
echo "Core files: schema.md, index.md, log.md"
