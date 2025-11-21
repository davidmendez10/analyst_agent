import logging
from datetime import datetime
from fetch_news import fetch_ai_startup_news
from process_articles import process_articles
from llm_extract import process_articles_with_llm
from utils import save_to_json, save_to_csv, print_summary

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def run_pipeline(
    output_json: str = "output.json",
    output_csv: str = "output.csv",
    enable_llm: bool = True
) -> None:
    start_time = datetime.now()
    logger.info("="*60)
    logger.info("Starting AI Startup News Pipeline")
    logger.info(f"Timestamp: {start_time}")
    logger.info("="*60)
    
    try:
        logger.info("\n[STAGE 1] Fetching news articles...")
        articles = fetch_ai_startup_news()
        
        if not articles:
            logger.warning("No articles fetched. Exiting pipeline.")
            return
        
        logger.info(f"Fetched {len(articles)} articles")
        
        logger.info("\n[STAGE 2] Processing articles...")
        articles = process_articles(articles)
        
        if not articles:
            logger.warning("No articles remaining after processing. Exiting pipeline.")
            return
        
        logger.info(f"{len(articles)} articles after processing")
        
        if enable_llm:
            logger.info("\n[STAGE 3] Extracting structured data with LLM...")
            try:
                articles = process_articles_with_llm(articles)
                logger.info(f"LLM extraction complete for {len(articles)} articles")
            except Exception as e:
                logger.error(f"LLM extraction failed: {e}")
                logger.info("Continuing without LLM extraction...")
        else:
            logger.info("\n[STAGE 3] Skipping LLM extraction (disabled)")
        
        logger.info("\n[STAGE 4] Saving results...")
        save_to_json(articles, output_json)
        save_to_csv(articles, output_csv)
        
        print_summary(articles)
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("="*60)
        logger.info(f"Pipeline completed successfully in {duration:.2f} seconds")
        logger.info(f"Output files: {output_json}, {output_csv}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='AI Startup News Aggregation Pipeline'
    )
    parser.add_argument(
        '--output-json',
        default='output.json',
        help='Path to output JSON file (default: output.json)'
    )
    parser.add_argument(
        '--output-csv',
        default='output.csv',
        help='Path to output CSV file (default: output.csv)'
    )
    parser.add_argument(
        '--no-llm',
        action='store_true',
        help='Disable LLM extraction (faster but less structured data)'
    )
    
    args = parser.parse_args()
    
    run_pipeline(
        output_json=args.output_json,
        output_csv=args.output_csv,
        enable_llm=not args.no_llm
    )
