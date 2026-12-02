#include "../qcommon/qcommon.h"

// Water FFT over 4..256 complex samples.

struct complex_s
{
	float real;
	float imag;
};

void FFT_Init(int *fftBitswap, complex_s *fftTrigTable)
{
	int fftIndex;
	int bit;

	for (fftIndex = 0; fftIndex < 256; fftIndex++)
	{
		fftBitswap[fftIndex] = 0;
		for (bit = 0; bit < 8; bit++)
		{
			if (fftIndex & (1 << bit))
				fftBitswap[fftIndex] |= 0x80 >> bit;
		}
		FastSinCos(fftIndex * 0.024543693f, &fftTrigTable[fftIndex].imag, &fftTrigTable[fftIndex].real);
	}
}

#if GFX_VERSION < 13
#pragma optimize("y", off)
#endif
void FFT(complex_s *data, unsigned long log2_count, unsigned long stride, int *bitSwap, complex_s *trigTable)
{
	int i;
	int count;
	int bitshave;
	int m;
	int mmax;
	int iStep;

	count = 1 << log2_count;
	bitshave = 8 - log2_count;
	for (i = 0; i < count; i++)
	{
		int j = bitSwap[i] >> bitshave;
		if (j < i)
		{
			complex_s *a = &data[i * stride];
			complex_s *b = &data[j * stride];
			complex_s temp = *a;
			*a = *b;
			*b = temp;
		}
	}

#if GFX_VERSION >= 13
	// first two passes fused into radix-4 butterflies (x87 asm on PC, see TRIED 12-02 l6)
	__asm
	{
		mov eax, stride
		mov edi, data
		mov ecx, count
		lea eax, [eax*8]
		shr ecx, 2
		lea esi, [edi+eax]
radix4:
		fld dword ptr [edi+4]
		fld dword ptr [edi+eax*2]
		fld dword ptr [edi+eax*2+4]
		fld dword ptr [edi]
		fld dword ptr [edi]
		fld dword ptr [edi+eax*2]
		fxch st(1)
		fadd dword ptr [esi]
		fxch st(1)
		fadd dword ptr [esi+eax*2]
		fld st(1)
		fld st(1)
		faddp st(1), st
		fxch st(2)
		fsubrp st(1), st
		fxch st(1)
		fstp dword ptr [edi]
		fstp dword ptr [edi+eax*2]
		fld dword ptr [edi+4]
		fld dword ptr [edi+eax*2+4]
		fxch st(1)
		fadd dword ptr [esi+4]
		fxch st(1)
		fadd dword ptr [esi+eax*2+4]
		fld st(1)
		fld st(1)
		faddp st(1), st
		fxch st(2)
		fsubrp st(1), st
		fxch st(1)
		fstp dword ptr [edi+4]
		fstp dword ptr [edi+eax*2+4]
		fsubr dword ptr [esi]
		fxch st(1)
		fsubr dword ptr [esi+eax*2+4]
		fld st(1)
		fld st(1)
		fsubp st(1), st
		fxch st(2)
		faddp st(1), st
		fxch st(1)
		fstp dword ptr [esi]
		fxch st(1)
		fsubr dword ptr [esi+eax*2]
		fxch st(1)
		fstp dword ptr [esi+eax*2]
		fxch st(1)
		fsubr dword ptr [esi+4]
		fld st(1)
		fld st(1)
		faddp st(1), st
		fxch st(2)
		fsubp st(1), st
		fxch st(1)
		fstp dword ptr [esi+4]
		fstp dword ptr [esi+eax*2+4]
		dec ecx
		lea edi, [edi+eax*4]
		lea esi, [esi+eax*4]
		jnz radix4
	}
#else
	// first two passes fused into radix-4 butterflies
	{
		complex_s *pa = *(complex_s *volatile *)&data;
		complex_s *pb = data + stride;
		unsigned int blockCount = (unsigned int)count >> 2;
		do
		{
			complex_s *pc = pa + 2 * stride;
			complex_s *pd = pb + 2 * stride;
			float savedRealA = pa->real;
			float savedImagA = pa->imag;
			float savedRealC = pc->real;
			float savedImagC = pc->imag;
			float t1r = pa->real + pb->real;
			float t2r = pc->real + pd->real;
			pa->real = t1r + t2r;
			pc->real = t1r - t2r;
			float t1i = pa->imag + pb->imag;
			float t2i = pc->imag + pd->imag;
			pa->imag = t1i + t2i;
			pc->imag = t1i - t2i;
			float dr = pb->real - savedRealA;
			float di = pd->imag - savedImagC;
			pb->real = dr - di;
			float cr = pd->real - savedRealC;
			pd->real = dr + di;
			float ai = pb->imag - savedImagA;
			pb->imag = cr + ai;
			pd->imag = ai - cr;
			pa += 4 * stride;
			pb += 4 * stride;
		} while (--blockCount);
	}
#endif

	bitshave = 5;
	for (mmax = 4; mmax < count; mmax = iStep)
	{
		iStep = mmax * 2;
		for (m = 0; m < mmax; m++)
		{
			float wr = trigTable[m << bitshave].real;
			float wi = trigTable[m << bitshave].imag;
			for (unsigned long k = m * stride; k < count * stride; k += iStep * stride)
			{
				complex_s *b = &data[k + mmax * stride];
				float tempr = wr * b->real - wi * b->imag;
				float tempi = wi * b->real + wr * b->imag;
				b->real = data[k].real - tempr;
				b->imag = data[k].imag - tempi;
				data[k].real += tempr;
				data[k].imag += tempi;
			}
		}
		bitshave--;
	}
}
#if GFX_VERSION < 13
#pragma optimize("", on)
#endif
