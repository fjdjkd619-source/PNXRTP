package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
/** Exact construction from the complete decoded native stable-locator key set.
 * A negative is usable only after the selected object and filter have been
 * verified and its exact immutable file identity remains unchanged. */
final class LocatorBloom {
 static final int BYTES=256,BITS=BYTES*8,K=4;
 static int digit(char c){return c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1;}
 static boolean valid(String id){if(id==null||id.length()!=64)return false;for(int i=0;i<64;i++)if(digit(id.charAt(i))<0)return false;return true;}
 static long word(String id,int at){long v=0;for(int i=0;i<16;i++)v=(v<<4)|digit(id.charAt(at+i));return v;}
 static long mix(long x){x=(x^(x>>>30))*0xbf58476d1ce4e5b9L;x=(x^(x>>>27))*0x94d049bb133111ebL;return x^(x>>>31);}
 static long first(String id){return mix(word(id,0)^word(id,32));}
 static long step(String id){return mix(word(id,16)^word(id,48))|1L;}
 static int bit(long a,long b,int k){return (int)(a+k*b)&(BITS-1);}
 static byte[] build(Collection<String> keys){byte[] f=new byte[BYTES];for(String id:keys){if(!valid(id))return null;long a=first(id),step=step(id);for(int k=0;k<K;k++){int b=bit(a,step,k);f[b>>>3]|=(byte)(1<<(b&7));}}return f;}
 static boolean might(byte[] f,String id){if(f==null||f.length!=BYTES||!valid(id))return true;long a=first(id),step=step(id);for(int k=0;k<K;k++){int b=bit(a,step,k);if((f[b>>>3]&(1<<(b&7)))==0)return false;}return true;}
}
