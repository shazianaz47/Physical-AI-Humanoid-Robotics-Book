#!/bin/bash

# Script for content updates in the Physical AI & Humanoid Robotics book project

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting content update process...${NC}"

# Function to display usage information
usage() {
    echo "Usage: $0 [options]"
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -a, --all      Update all content (rebuild everything)"
    echo "  -c, --content  Update specific content file or directory"
    echo "  -d, --deploy   Deploy updated content to production"
    echo ""
    echo "Examples:"
    echo "  $0 --all                    # Rebuild entire book"
    echo "  $0 --content docs/chapter1   # Update specific chapter"
    echo "  $0 --content docs/chapter1 --deploy  # Update and deploy"
}

# Default values
UPDATE_ALL=false
CONTENT_PATH=""
DEPLOY=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            usage
            exit 0
            ;;
        -a|--all)
            UPDATE_ALL=true
            shift
            ;;
        -c|--content)
            CONTENT_PATH="$2"
            shift 2
            ;;
        -d|--deploy)
            DEPLOY=true
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            usage
            exit 1
            ;;
    esac
done

# Validate that we have the required tools
if ! command -v npm &> /dev/null; then
    echo -e "${RED}npm is required but not installed. Aborting.${NC}"
    exit 1
fi

if ! command -v git &> /dev/null; then
    echo -e "${RED}git is required but not installed. Aborting.${NC}"
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "package.json" ] || [ ! -d "docs" ]; then
    echo -e "${RED}This script should be run from the frontend directory with docs/ and package.json${NC}"
    exit 1
fi

# Function to update specific content
update_content() {
    local path="$1"
    echo -e "${YELLOW}Updating content at: $path${NC}"
    
    # Validate content files
    if [ -d "$path" ]; then
        find "$path" -name "*.md" -o -name "*.mdx" | while read file; do
            echo "Validating: $file"
            # Add validation checks here if needed
        done
    elif [ -f "$path" ]; then
        echo "Validating: $path"
        # Add validation checks here if needed
    fi
}

# Function to rebuild the book
rebuild_book() {
    echo -e "${YELLOW}Rebuilding the book...${NC}"
    
    # Install dependencies
    echo "Installing dependencies..."
    npm install
    
    # Build the site
    echo "Building Docusaurus site..."
    npm run build
    
    echo -e "${GREEN}Book rebuilt successfully!${NC}"
}

# Function to deploy content
deploy_content() {
    echo -e "${YELLOW}Deploying content...${NC}"
    
    # Check for uncommitted changes
    if ! git diff-index --quiet HEAD --; then
        echo -e "${RED}There are uncommitted changes in the repository. Please commit or stash them before deploying.${NC}"
        exit 1
    fi
    
    # Build the site first
    rebuild_book
    
    # Deploy using docusaurus command
    if [ -f "node_modules/.bin/docusaurus" ]; then
        echo "Deploying using Docusaurus..."
        npx docusaurus deploy
    else
        echo -e "${RED}Docusaurus CLI not found. Please run from the frontend directory where Docusaurus is installed.${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}Content deployed successfully!${NC}"
}

# Main execution logic
if [ "$UPDATE_ALL" = true ]; then
    echo -e "${GREEN}Updating all content...${NC}"
    rebuild_book
elif [ -n "$CONTENT_PATH" ]; then
    echo -e "${GREEN}Updating specific content...${NC}"
    update_content "$CONTENT_PATH"
else
    echo -e "${YELLOW}No update operation specified. Use --help for options.${NC}"
    usage
    exit 0
fi

# Deploy if requested
if [ "$DEPLOY" = true ]; then
    deploy_content
fi

echo -e "${GREEN}Content update process completed.${NC}"