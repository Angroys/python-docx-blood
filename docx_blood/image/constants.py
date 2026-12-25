"""Codes that image files use."""


class JPEG_MARKER_CODE:
    TEM = b"\x01"
    DHT = b"\xc4"
    DAC = b"\xcc"
    JPG = b"\xc8"
    SOF0 = b"\xc0"
    SOF1 = b"\xc1"
    SOF2 = b"\xc2"
    SOF3 = b"\xc3"
    SOF5 = b"\xc5"
    SOF6 = b"\xc6"
    SOF7 = b"\xc7"
    SOF9 = b"\xc9"
    SOFA = b"\xca"
    SOFB = b"\xcb"
    SOFD = b"\xcd"
    SOFE = b"\xce"
    SOFF = b"\xcf"
    RST0 = b"\xd0"
    RST1 = b"\xd1"
    RST2 = b"\xd2"
    RST3 = b"\xd3"
    RST4 = b"\xd4"
    RST5 = b"\xd5"
    RST6 = b"\xd6"
    RST7 = b"\xd7"
    SOI = b"\xd8"
    EOI = b"\xd9"
    SOS = b"\xda"
    DQT = b"\xdb"
    DNL = b"\xdc"
    DRI = b"\xdd"
    DHP = b"\xde"
    EXP = b"\xdf"
    APP0 = b"\xe0"
    APP1 = b"\xe1"
    APP2 = b"\xe2"
    APP3 = b"\xe3"
    APP4 = b"\xe4"
    APP5 = b"\xe5"
    APP6 = b"\xe6"
    APP7 = b"\xe7"
    APP8 = b"\xe8"
    APP9 = b"\xe9"
    APPA = b"\xea"
    APPB = b"\xeb"
    APPC = b"\xec"
    APPD = b"\xed"
    APPE = b"\xee"
    APPF = b"\xef"
    STANDALONE_MARKERS = (TEM, SOI, EOI, RST0, RST1, RST2, RST3, RST4, RST5, RST6, RST7)
    SOF_MARKER_CODES = (SOF0, SOF1, SOF2, SOF3, SOF5, SOF6, SOF7, SOF9, SOFA, SOFB, SOFD, SOFE, SOFF)
    marker_names = {
        b"\x00": "UNKNOWN",
        b"\xc0": "SOF0",
        b"\xc2": "SOF2",
        b"\xc4": "DHT",
        b"\xda": "SOS",
        b"\xd8": "SOI",
        b"\xd9": "EOI",
        b"\xdb": "DQT",
        b"\xe0": "APP0",
        b"\xe1": "APP1",
        b"\xe2": "APP2",
        b"\xed": "APP13",
        b"\xee": "APP14",
    }

    @classmethod
    def is_standalone(cls, marker_code):
        return marker_code in cls.STANDALONE_MARKERS


class MIME_TYPE:
    BMP = "image/bmp"
    GIF = "image/gif"
    JPEG = "image/jpeg"
    PNG = "image/png"
    TIFF = "image/tiff"


class PNG_CHUNK_TYPE:
    IHDR = "IHDR"
    pHYs = "pHYs"
    IEND = "IEND"


class TIFF_FLD_TYPE:
    BYTE = 1
    ASCII = 2
    SHORT = 3
    LONG = 4
    RATIONAL = 5
    field_type_names = {
        1: "BYTE",
        2: "ASCII char",
        3: "SHORT",
        4: "LONG",
        5: "RATIONAL",
    }


TIFF_FLD = TIFF_FLD_TYPE


class TIFF_TAG:
    IMAGE_WIDTH = 256
    IMAGE_LENGTH = 257
    X_RESOLUTION = 282
    Y_RESOLUTION = 283
    RESOLUTION_UNIT = 296
    tag_names = {
        254: "NewSubfileType",
        256: "ImageWidth",
        257: "ImageLength",
        258: "BitsPerSample",
        259: "Compression",
        262: "PhotometricInterpretation",
        270: "ImageDescription",
        271: "Make",
        272: "Model",
        273: "StripOffsets",
        274: "Orientation",
        277: "SamplesPerPixel",
        279: "StripByteCounts",
        282: "XResolution",
        283: "YResolution",
        284: "PlanarConfiguration",
        296: "ResolutionUnit",
        305: "Software",
        306: "DateTime",
        531: "YCbCrPositioning",
        34665: "ExifTag",
        34853: "GPS IFD",
        50341: "PrintImageMatching",
    }
