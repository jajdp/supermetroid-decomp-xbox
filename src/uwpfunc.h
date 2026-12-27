#pragma once
#ifndef _UWP_FUNC_H
#define _UWP_FUNC_H

#ifdef __cplusplus
extern "C" {
#endif
	void uwp_get_localfolder(const char* path, char* outChar);
	int uwp_replace_file(const char* from, const char* to);
	void uwp_create_save_dir(void);

#ifdef __cplusplus
}
#endif

#endif _UWP_FUNC_H