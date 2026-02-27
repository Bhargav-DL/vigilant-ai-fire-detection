import argparse
from pathlib import Path
from ultralytics import YOLO

def parse_args():
    parser = argparse.ArgumentParser(description="Export YOLO model to TensorRT engine")
    
    parser.add_argument("--model", type=str, required=True,
                        help="Path to trained model (.pt file), e.g. best.pt")
    
    parser.add_argument("--format", type=str, default="engine",
                        help="Export format (default: engine = TensorRT)")
    
    parser.add_argument("--imgsz", type=int, default=640,
                        help="Image size for inference (default: 640)")
    
    parser.add_argument("--half", action="store_true",
                        help="Export in FP16 (half precision) - recommended for Jetson")
    
    parser.add_argument("--int8", action="store_true",
                        help="Export in INT8 (needs --data for calibration)")
    
    parser.add_argument("--data", type=str, default=None,
                        help="Path to data.yaml for INT8 calibration (required if --int8)")
    
    parser.add_argument("--batch", type=int, default=1,
                        help="Batch size for the engine (usually 1 for real-time video)")
    
    parser.add_argument("--workspace", type=float, default=None,
                        help="Max workspace size in GiB for TensorRT builder (None = auto)")
    
    parser.add_argument("--dynamic", action="store_true",
                        help="Enable dynamic shapes (useful if input size varies)")
    
    parser.add_argument("--device", type=str, default="0",
                        help="GPU device to use during export (default: 0)")
    
    parser.add_argument("--simplify", action="store_true",
                        help="Simplify ONNX before TensorRT conversion")
    
    return parser.parse_args()


def main():
    args = parse_args()
    
    model_path = Path(args.model)
    if not model_path.is_file():
        raise FileNotFoundError(f"Model not found: {model_path}")
    
    print(f"\n=== Starting TensorRT Export ===")
    print(f"Model        : {model_path}")
    print(f"Format       : {args.format}")
    print(f"Image size   : {args.imgsz}")
    print(f"Precision    : {'INT8' if args.int8 else 'FP16' if args.half else 'FP32'}")
    print(f"Batch size   : {args.batch}")
    print(f"Dynamic      : {'Yes' if args.dynamic else 'No'}")
    print(f"Device       : {args.device}")
    
    model = YOLO(model_path)
    
    export_kwargs = {
        "format": args.format,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "device": args.device,
        "dynamic": args.dynamic,
        "simplify": args.simplify,
    }
    
    if args.half:
        export_kwargs["half"] = True
    
    if args.int8:
        if not args.data:
            raise ValueError("--int8 requires --data path to calibration dataset yaml")
        export_kwargs["int8"] = True
        export_kwargs["data"] = args.data
    
    if args.workspace is not None:
        export_kwargs["workspace"] = args.workspace

    try:
        engine_path = model.export(**export_kwargs)
        print(f"\nExport successful!")
        print(f"TensorRT engine saved to: {engine_path}")
        print(f"Size: {Path(engine_path).stat().st_size / (1024**2):.1f} MB")
    except Exception as e:
        print(f"\nExport failed: {e}")
        print("Common fixes:")
        print("  • Make sure TensorRT & CUDA are correctly installed via JetPack")
        print("  • Try smaller imgsz (e.g. 416) if out-of-memory")
        print("  • Reduce workspace (e.g. --workspace 2)")
        print("  • Export on the Jetson device itself (not cross-export)")
        raise

if __name__ == "__main__":
    main()