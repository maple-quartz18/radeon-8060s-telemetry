"""Decode the audited little-endian DpmClocks_t_v14_0_1 464-byte layout."""
import argparse,hashlib,json,struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('file',type=Path);a=p.parse_args();b=a.file.read_bytes()
if len(b)!=464:raise SystemExit(f'expected 464 bytes, got {len(b)}')
names=['DcfClocks','DispClocks','DppClocks','SocClocks','VClocks0','VClocks1','DClocks0','DClocks1','VPEClocks','FclkClocks_Freq','FclkClocks_Voltage','SocVoltage']
d={name:list(struct.unpack_from('<8I',b,32*i)) for i,name in enumerate(names)}
d['mem_pstates']=[]
for i in range(4):
 uclk,memclk,voltage,ratio=struct.unpack_from('<IIIB',b,384+i*16)
 d['mem_pstates'].append({'uclk_mhz':uclk,'memclk_mhz':memclk,'voltage_raw_q2':voltage,'voltage_mV_header_scale':voltage/4,'wck_ratio_raw':ratio,'spare_hex':b[397+i*16:400+i*16].hex()})
counts=['dcf','disp_dpp','soc','vcn0','vcn1','vpe','mem','fclk'];d['enabled_counts']=dict(zip(counts,b[448:456]));d['min_gfxclk_mhz'],d['max_gfxclk_mhz']=struct.unpack_from('<2I',b,456)
d['fclk_voltage_mV_header_scale']=[x/4 for x in d['FclkClocks_Voltage']];d['soc_voltage_mV_header_scale']=[x/4 for x in d['SocVoltage']]
d['sha256']=hashlib.sha256(b).hexdigest();print(json.dumps(d,indent=2))
