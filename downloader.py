#!/usr/bin/env python3
"""
YouTube Batch MP3 Downloader
Automatically downloads multiple YouTube videos as 128kbps MP3
"""

import yt_dlp
import os
import sys
from datetime import datetime
from pathlib import Path

class YouTubeBatchDownloader:
    def __init__(self, output_base="downloads"):
        """Initialize the downloader with output directory"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.output_dir = Path(output_base) / timestamp
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Counter for tracking
        self.success_count = 0
        self.error_count = 0
        
    def progress_hook(self, d):
        """Progress callback function"""
        if d['status'] == 'downloading':
            filename = d.get('filename', 'Unknown').split('/')[-1]
            percent = d.get('_percent_str', '0%').strip()
            speed = d.get('_speed_str', 'N/A').strip()
            print(f"\r📥 {filename[:50]:50} | {percent:>6} | Speed: {speed}", end='', flush=True)
        elif d['status'] == 'finished':
            self.success_count += 1
            title = d['info_dict'].get('title', 'Unknown')
            print(f"\r✅ [{self.success_count}] Downloaded: {title[:60]}" + " " * 50)
            
    def get_urls_from_file(self, file_path='urls.txt'):
        """Read URLs from file with error handling"""
        urls = []
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            print("Please create a 'urls.txt' file with YouTube links (one per line)")
            return urls
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                    
                # Validate URL (basic check)
                if 'youtube.com/watch' in line or 'youtu.be/' in line:
                    urls.append(line)
                else:
                    print(f"⚠️  Line {line_num}: Invalid YouTube URL - {line[:50]}...")
                    
        return urls
    
    def download_from_list(self, file_path='urls.txt'):
        """Main download function"""
        print("=" * 70)
        print("🎵 YouTube Batch MP3 Downloader")
        print("=" * 70)
        
        # Get URLs
        urls = self.get_urls_from_file(file_path)
        
        if not urls:
            print("\nNo valid URLs found. Please add YouTube links to 'urls.txt'")
            print("\nExample format:")
            print("# My Music Playlist")
            print("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            print("https://youtu.be/VIDEO_ID_HERE")
            return
        
        print(f"\n📋 Found {len(urls)} valid URLs to process")
        print(f"📁 Output folder: {self.output_dir}")
        print("-" * 70)
        
        # yt-dlp configuration for 128kbps MP3
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '128',
            }],
            'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
            'writethumbnail': True,
            'embedthumbnail': True,
            'addmetadata': True,
            'ignoreerrors': True,
            'nooverwrites': True,
            'progress_hooks': [self.progress_hook],
            'quiet': False,
            'no_warnings': False,
            'extract_flat': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print("🚀 Starting downloads...\n")
                ydl.download(urls)
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Download interrupted by user")
        except Exception as e:
            print(f"\n❌ Error: {e}")
        finally:
            # Summary
            print("\n" + "=" * 70)
            print("📊 DOWNLOAD SUMMARY")
            print("=" * 70)
            print(f"✅ Successful: {self.success_count}")
            print(f"❌ Failed:     {self.error_count}")
            print(f"📁 Location:    {self.output_dir}")
            print("=" * 70)
            
            # List downloaded files
            if self.success_count > 0:
                print("\n📄 Downloaded files:")
                for i, mp3_file in enumerate(sorted(self.output_dir.glob("*.mp3")), 1):
                    size_mb = mp3_file.stat().st_size / (1024 * 1024)
                    print(f"  {i:2}. {mp3_file.name[:50]:50} ({size_mb:.1f} MB)")
            
            print("\n🎉 Process complete!")

def main():
    """Main entry point"""
    # Check dependencies
    try:
        import yt_dlp
    except ImportError:
        print("❌ yt-dlp not installed!")
        print("Install it with: pip install yt-dlp")
        return
    
    # Create downloader instance
    downloader = YouTubeBatchDownloader()
    
    # Start download
    downloader.download_from_list()
    
    # Keep window open on Windows
    if os.name == 'nt':
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()