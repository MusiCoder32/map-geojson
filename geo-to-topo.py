import os
import subprocess

def convert_geojson_to_topojson(root_dir):
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith('.json'):
                geojson_path = os.path.join(dirpath, filename)
                topojson_path = geojson_path.replace('.json', '.topojson')
                cmd = [
                    'mapshaper',
                    geojson_path,
                    '-o',
                    'format=topojson',
                    topojson_path
                ]
                print(f"转换: {geojson_path} -> {topojson_path}")
                subprocess.run(cmd, check=True)

if __name__ == "__main__":
    convert_geojson_to_topojson("中国")
    print("全部geojson已转换为topojson。")