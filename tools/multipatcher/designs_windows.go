//go:build windows

package main

// The menu designs of Satoru (src/designs.bin, tools/menuicons/make_designs.py), as the window
// uses them: the bright icon palette's tile colours (each with its darker lower edge) and the two
// colours of the logo. Generated from designs.bin; same order and names as Satoru's Display >
// Design.
type uiDesign struct {
	name                     string
	build, patch, save, misc [2]uint32 // COLORREF: the tiles "Create ROM", "Patch ROM", "Saves", "Limits"
	logo                     [2]uint32 // the logo's light and dark blocks
}

var designs = []uiDesign{
	{"Satoru", [2]uint32{0x58A820, 0x387010}, [2]uint32{0x2888F0, 0x1858A0}, [2]uint32{0xF08038, 0xA05828}, [2]uint32{0xD85890, 0x904060}, [2]uint32{0xE0A018, 0xE85000}},
	{"Berry", [2]uint32{0x8028E0, 0x501898}, [2]uint32{0xA058F0, 0x7040A0}, [2]uint32{0xF85060, 0xA83040}, [2]uint32{0xE84090, 0x982860}, [2]uint32{0x9040F0, 0xF85068}},
	{"Indigo", [2]uint32{0xC84080, 0x882850}, [2]uint32{0xA83840, 0x702828}, [2]uint32{0xD84858, 0x903038}, [2]uint32{0xE868A0, 0x984868}, [2]uint32{0xF87890, 0xC83050}},
	{"Glacier", [2]uint32{0xD8B858, 0x908038}, [2]uint32{0xE8C878, 0x988850}, [2]uint32{0xD89038, 0x906028}, [2]uint32{0xC87840, 0x885028}, [2]uint32{0xF8E090, 0xD88838}},
	{"Arctic", [2]uint32{0x988078, 0x685850}, [2]uint32{0xD88038, 0x905828}, [2]uint32{0x807060, 0x584840}, [2]uint32{0x705850, 0x504038}, [2]uint32{0xF8F0E8, 0xB0A090}},
	{"Lime", [2]uint32{0x409028, 0x286018}, [2]uint32{0x587818, 0x385010}, [2]uint32{0x28B058, 0x187838}, [2]uint32{0x30C890, 0x208860}, [2]uint32{0x40E0A8, 0x38A030}},
	{"Sunset", [2]uint32{0x3040E0, 0x202898}, [2]uint32{0x5838C8, 0x382888}, [2]uint32{0x1878F0, 0x1050A0}, [2]uint32{0x28A8F8, 0x1870A8}, [2]uint32{0x38B8F8, 0x3050E8}},
	{"Onyx", [2]uint32{0x3028C8, 0x201888}, [2]uint32{0x403830, 0x282020}, [2]uint32{0x504840, 0x303028}, [2]uint32{0x686058, 0x484040}, [2]uint32{0xD0C8C8, 0x3028D0}},
	{"Gold", [2]uint32{0x2878A8, 0x185070}, [2]uint32{0x186090, 0x104060}, [2]uint32{0x2890C8, 0x186088}, [2]uint32{0x30A0C8, 0x206888}, [2]uint32{0x58D0F8, 0x1880B8}},
	{"Classic", [2]uint32{0x602890, 0x401860}, [2]uint32{0x306038, 0x204028}, [2]uint32{0x388058, 0x285838}, [2]uint32{0x409068, 0x286048}, [2]uint32{0x38B8A0, 0x386838}},
}
