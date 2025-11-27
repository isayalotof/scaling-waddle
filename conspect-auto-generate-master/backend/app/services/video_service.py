"""Video processing service."""

import os
import tempfile
import subprocess
from typing import Optional, BinaryIO
from pathlib import Path

import ffmpeg


class VideoProcessor:
    """Video processing utilities using ffmpeg."""

    @staticmethod
    def extract_audio(
        video_path: str, 
        output_path: Optional[str] = None
    ) -> str:
        """
        Extract audio from video file.

        Args:
            video_path: Path to video file
            output_path: Output audio file path (optional)

        Returns:
            Path to extracted audio file

        Raises:
            RuntimeError: If extraction fails
        """
        if output_path is None:
            output_path = video_path.rsplit('.', 1)[0] + '.wav'

        try:
            # Extract audio as WAV for Vosk
            stream = ffmpeg.input(video_path)
            stream = ffmpeg.output(
                stream, 
                output_path,
                acodec='pcm_s16le',  # WAV format
                ac=1,  # Mono
                ar='16000'  # 16kHz sample rate for Vosk
            )
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            return output_path
        except ffmpeg.Error as e:
            raise RuntimeError(f"Failed to extract audio: {e.stderr}")

    @staticmethod
    def get_video_duration(video_path: str) -> float:
        """
        Get video duration in seconds.

        Args:
            video_path: Path to video file

        Returns:
            Duration in seconds

        Raises:
            RuntimeError: If unable to get duration
        """
        try:
            probe = ffmpeg.probe(video_path)
            duration = float(probe['format']['duration'])
            return duration
        except (ffmpeg.Error, KeyError, ValueError) as e:
            raise RuntimeError(f"Failed to get video duration: {e}")

    @staticmethod
    def get_video_info(video_path: str) -> dict:
        """
        Get video information.

        Args:
            video_path: Path to video file

        Returns:
            Dictionary with video info

        Raises:
            RuntimeError: If unable to get info
        """
        try:
            probe = ffmpeg.probe(video_path)
            
            video_stream = next(
                (s for s in probe['streams'] if s['codec_type'] == 'video'), 
                None
            )
            audio_stream = next(
                (s for s in probe['streams'] if s['codec_type'] == 'audio'), 
                None
            )
            
            info = {
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'format': probe['format']['format_name'],
            }
            
            if video_stream:
                info['width'] = video_stream.get('width')
                info['height'] = video_stream.get('height')
                info['video_codec'] = video_stream.get('codec_name')
                
            if audio_stream:
                info['audio_codec'] = audio_stream.get('codec_name')
                info['sample_rate'] = audio_stream.get('sample_rate')
                
            return info
        except (ffmpeg.Error, KeyError, ValueError) as e:
            raise RuntimeError(f"Failed to get video info: {e}")

    @staticmethod
    def convert_audio_to_wav(
        audio_path: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Convert audio file to WAV format for Vosk.

        Args:
            audio_path: Path to audio file
            output_path: Output WAV file path (optional)

        Returns:
            Path to converted WAV file

        Raises:
            RuntimeError: If conversion fails
        """
        if output_path is None:
            output_path = audio_path.rsplit('.', 1)[0] + '.wav'

        try:
            # Convert audio to WAV format for Vosk
            stream = ffmpeg.input(audio_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                acodec='pcm_s16le',  # WAV format
                ac=1,  # Mono
                ar='16000'  # 16kHz sample rate for Vosk
            )
            ffmpeg.run(stream, overwrite_output=True, quiet=True)
            
            return output_path
        except ffmpeg.Error as e:
            raise RuntimeError(f"Failed to convert audio: {e.stderr}")

    @staticmethod
    def is_audio_file(file_path: str) -> bool:
        """
        Check if file is an audio file (no video stream).

        Args:
            file_path: Path to file

        Returns:
            True if audio file
        """
        try:
            probe = ffmpeg.probe(file_path)
            video_stream = next(
                (s for s in probe['streams'] if s['codec_type'] == 'video'),
                None
            )
            audio_stream = next(
                (s for s in probe['streams'] if s['codec_type'] == 'audio'),
                None
            )
            return audio_stream is not None and video_stream is None
        except Exception:
            return False

    @staticmethod
    def validate_video_file(file_path: str) -> bool:
        """
        Validate if file is a valid video.

        Args:
            file_path: Path to file

        Returns:
            True if valid video file
        """
        try:
            probe = ffmpeg.probe(file_path)
            # Check if has video stream
            video_stream = next(
                (s for s in probe['streams'] if s['codec_type'] == 'video'),
                None
            )
            return video_stream is not None
        except Exception:
            return False

