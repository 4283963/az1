from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class AudioType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    BACKGROUND: _ClassVar[AudioType]
    VOCAL: _ClassVar[AudioType]
    EFFECT: _ClassVar[AudioType]

class OutputFormat(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    MP3: _ClassVar[OutputFormat]
    MP4: _ClassVar[OutputFormat]

class VideoStyle(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    AURORA: _ClassVar[VideoStyle]
    WAVEFORM: _ClassVar[VideoStyle]
    PARTICLES: _ClassVar[VideoStyle]
    GRADIENT: _ClassVar[VideoStyle]
BACKGROUND: AudioType
VOCAL: AudioType
EFFECT: AudioType
MP3: OutputFormat
MP4: OutputFormat
AURORA: VideoStyle
WAVEFORM: VideoStyle
PARTICLES: VideoStyle
GRADIENT: VideoStyle

class AudioTrack(_message.Message):
    __slots__ = ("id", "type", "file_path", "start_timestamp", "duration", "volume", "fade_in", "fade_out")
    ID_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    FILE_PATH_FIELD_NUMBER: _ClassVar[int]
    START_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    VOLUME_FIELD_NUMBER: _ClassVar[int]
    FADE_IN_FIELD_NUMBER: _ClassVar[int]
    FADE_OUT_FIELD_NUMBER: _ClassVar[int]
    id: str
    type: AudioType
    file_path: str
    start_timestamp: float
    duration: float
    volume: float
    fade_in: float
    fade_out: float
    def __init__(self, id: _Optional[str] = ..., type: _Optional[_Union[AudioType, str]] = ..., file_path: _Optional[str] = ..., start_timestamp: _Optional[float] = ..., duration: _Optional[float] = ..., volume: _Optional[float] = ..., fade_in: _Optional[float] = ..., fade_out: _Optional[float] = ...) -> None: ...

class SubtitleItem(_message.Message):
    __slots__ = ("id", "text", "start_time", "end_time", "font_color", "font_size", "align")
    ID_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    FONT_COLOR_FIELD_NUMBER: _ClassVar[int]
    FONT_SIZE_FIELD_NUMBER: _ClassVar[int]
    ALIGN_FIELD_NUMBER: _ClassVar[int]
    id: str
    text: str
    start_time: float
    end_time: float
    font_color: str
    font_size: int
    align: str
    def __init__(self, id: _Optional[str] = ..., text: _Optional[str] = ..., start_time: _Optional[float] = ..., end_time: _Optional[float] = ..., font_color: _Optional[str] = ..., font_size: _Optional[int] = ..., align: _Optional[str] = ...) -> None: ...

class VideoConfig(_message.Message):
    __slots__ = ("format", "width", "height", "fps", "style", "background_color", "cover_image")
    FORMAT_FIELD_NUMBER: _ClassVar[int]
    WIDTH_FIELD_NUMBER: _ClassVar[int]
    HEIGHT_FIELD_NUMBER: _ClassVar[int]
    FPS_FIELD_NUMBER: _ClassVar[int]
    STYLE_FIELD_NUMBER: _ClassVar[int]
    BACKGROUND_COLOR_FIELD_NUMBER: _ClassVar[int]
    COVER_IMAGE_FIELD_NUMBER: _ClassVar[int]
    format: OutputFormat
    width: int
    height: int
    fps: int
    style: VideoStyle
    background_color: str
    cover_image: str
    def __init__(self, format: _Optional[_Union[OutputFormat, str]] = ..., width: _Optional[int] = ..., height: _Optional[int] = ..., fps: _Optional[int] = ..., style: _Optional[_Union[VideoStyle, str]] = ..., background_color: _Optional[str] = ..., cover_image: _Optional[str] = ...) -> None: ...

class MixRequest(_message.Message):
    __slots__ = ("project_id", "tracks", "total_duration", "sample_rate", "bitrate", "output_format", "subtitles", "video_config")
    PROJECT_ID_FIELD_NUMBER: _ClassVar[int]
    TRACKS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_DURATION_FIELD_NUMBER: _ClassVar[int]
    SAMPLE_RATE_FIELD_NUMBER: _ClassVar[int]
    BITRATE_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_FORMAT_FIELD_NUMBER: _ClassVar[int]
    SUBTITLES_FIELD_NUMBER: _ClassVar[int]
    VIDEO_CONFIG_FIELD_NUMBER: _ClassVar[int]
    project_id: str
    tracks: _containers.RepeatedCompositeFieldContainer[AudioTrack]
    total_duration: float
    sample_rate: int
    bitrate: int
    output_format: OutputFormat
    subtitles: _containers.RepeatedCompositeFieldContainer[SubtitleItem]
    video_config: VideoConfig
    def __init__(self, project_id: _Optional[str] = ..., tracks: _Optional[_Iterable[_Union[AudioTrack, _Mapping]]] = ..., total_duration: _Optional[float] = ..., sample_rate: _Optional[int] = ..., bitrate: _Optional[int] = ..., output_format: _Optional[_Union[OutputFormat, str]] = ..., subtitles: _Optional[_Iterable[_Union[SubtitleItem, _Mapping]]] = ..., video_config: _Optional[_Union[VideoConfig, _Mapping]] = ...) -> None: ...

class MixResponse(_message.Message):
    __slots__ = ("status", "output_path", "download_url", "process_duration", "error_message", "output_format")
    STATUS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_PATH_FIELD_NUMBER: _ClassVar[int]
    DOWNLOAD_URL_FIELD_NUMBER: _ClassVar[int]
    PROCESS_DURATION_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_FORMAT_FIELD_NUMBER: _ClassVar[int]
    status: str
    output_path: str
    download_url: str
    process_duration: float
    error_message: str
    output_format: str
    def __init__(self, status: _Optional[str] = ..., output_path: _Optional[str] = ..., download_url: _Optional[str] = ..., process_duration: _Optional[float] = ..., error_message: _Optional[str] = ..., output_format: _Optional[str] = ...) -> None: ...
