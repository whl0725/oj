<template>
  <div class="rich-editor">
    <Ckeditor v-model="data" :editor="ClassicEditor" :config="editorConfig" />
  </div>
</template>

<script>
import { Ckeditor } from '@ckeditor/ckeditor5-vue'
import {
  ClassicEditor,
  Essentials,
  Paragraph,
  Heading,
  Bold,
  Italic,
  Underline,
  Strikethrough,
  Subscript,
  Superscript,
  Font,
  Alignment,
  Link,
  List,
  ListProperties,
  Indent,
  IndentBlock,
  BlockQuote,
  Table,
  TableToolbar,
  TableProperties,
  TableCellProperties,
  TableColumnResize,
  HorizontalLine,
  Code,
  CodeBlock,
  Image,
  ImageToolbar,
  ImageUpload,
  ImageResize,
  ImageStyle,
  ImageCaption,
  ImageInsert,
  FileRepository,
  SourceEditing,
  GeneralHtmlSupport,
  Autoformat,
  RemoveFormat,
  PasteFromOffice,
  Undo
} from 'ckeditor5'
import 'ckeditor5/ckeditor5.css'
import translations from 'ckeditor5/translations/zh-cn.js'
import request from '@/utils/request'

// 后端返回的图片地址是 /media/xxx 这种相对路径，编辑时需要补全域名才能预览
const API_ORIGIN = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

const toAbsolute = (html) => {
  if (!html) return ''
  return html.replace(/(src|href)="(\/media\/[^"]*)"/g, (match, attr, url) => `${attr}="${API_ORIGIN}${url}"`)
}

const toRelative = (html) => {
  if (!html || !API_ORIGIN) return html || ''
  return html.split(`="${API_ORIGIN}/media/`).join('="/media/')
}

// 图片上传适配器：对接 django_ckeditor_5 的 /ckeditor5/image_upload/ 接口
class UploadAdapter {
  constructor(loader) {
    this.loader = loader
  }

  upload() {
    return this.loader.file.then(
      (file) =>
        new Promise((resolve, reject) => {
          const formData = new FormData()
          formData.append('upload', file)
          request({
            url: '/ckeditor5/image_upload/',
            method: 'post',
            data: formData
          })
            .then((res) => {
              const url = res && res.url
              if (!url) {
                reject('图片上传失败：未返回图片地址')
                return
              }
              resolve({ default: url.startsWith('http') ? url : `${API_ORIGIN}${url}` })
            })
            .catch((error) => {
              const message = error?.response?.data?.error?.message || '图片上传失败，请确认后端已开启上传权限'
              reject(message)
            })
        })
    )
  }

  abort() {}
}

// 用自定义上传适配器替换默认实现
function UploadAdapterPlugin(editor) {
  editor.plugins.get('FileRepository').createUploadAdapter = (loader) => new UploadAdapter(loader)
}

const createEditorConfig = () => ({
  licenseKey: 'GPL',
  language: 'zh-cn',
  translations: [translations],
  placeholder: '请输入公告内容…',
  plugins: [
    Essentials,
    Paragraph,
    Heading,
    Bold,
    Italic,
    Underline,
    Strikethrough,
    Subscript,
    Superscript,
    Font,
    Alignment,
    Link,
    List,
    ListProperties,
    Indent,
    IndentBlock,
    BlockQuote,
    Table,
    TableToolbar,
    TableProperties,
    TableCellProperties,
    TableColumnResize,
    HorizontalLine,
    Code,
    CodeBlock,
    Image,
    ImageToolbar,
    ImageUpload,
    ImageResize,
    ImageStyle,
    ImageCaption,
    ImageInsert,
    FileRepository,
    SourceEditing,
    GeneralHtmlSupport,
    Autoformat,
    RemoveFormat,
    PasteFromOffice,
    Undo
  ],
  toolbar: [
    'undo', 'redo', '|',
    'heading', '|',
    'fontFamily', 'fontSize', 'fontColor', 'fontBackgroundColor', '|',
    'bold', 'italic', 'underline', 'strikethrough', 'subscript', 'superscript', 'code', '|',
    'alignment', '|',
    'bulletedList', 'numberedList', 'outdent', 'indent', '|',
    'link', 'uploadImage', 'insertTable', 'blockQuote', 'horizontalLine', '|',
    'removeFormat', 'sourceEditing'
  ],
  image: {
    toolbar: ['imageStyle:inline', 'imageStyle:block', 'imageStyle:side', '|', 'toggleImageCaption', 'imageTextAlternative']
  },
  table: {
    contentToolbar: ['tableColumn', 'tableRow', 'mergeTableCells', 'tableProperties', 'tableCellProperties']
  },
  htmlSupport: {
    allow: [
      {
        name: /.*/,
        attributes: true,
        classes: true,
        styles: true
      }
    ]
  },
  extraPlugins: [UploadAdapterPlugin]
})

export default {
  name: 'RichEditor',
  components: { Ckeditor },
  props: {
    modelValue: {
      type: String,
      default: ''
    }
  },
  emits: ['update:modelValue'],
  data() {
    return {
      data: toAbsolute(this.modelValue),
      ClassicEditor,
      editorConfig: createEditorConfig()
    }
  },
  watch: {
    modelValue(val) {
      const next = toAbsolute(val)
      if (next !== this.data) this.data = next
    },
    data(val) {
      const html = toRelative(val)
      if (html !== this.modelValue) this.$emit('update:modelValue', html)
    }
  }
}
</script>

<style scoped>
.rich-editor {
  width: 100%;
}

.rich-editor :deep(.ck-editor__editable) {
  min-height: 320px;
  max-height: 520px;
  overflow-y: auto;
}

.rich-editor :deep(.ck.ck-editor__main > .ck-editor__editable) {
  background-color: #fff;
}

/* 源码模式：让代码区域可滚动 */
.rich-editor :deep(.ck-source-editing-area) {
  display: flex;
  flex-direction: column;
  max-height: 520px;
  overflow: hidden;
}

.rich-editor :deep(.ck-source-editing-area::after) {
  display: none;
}

.rich-editor :deep(.ck-source-editing-area textarea) {
  position: static;
  flex: 1;
  width: 100%;
  height: auto;
  min-height: 320px;
  max-height: 520px;
  overflow-y: auto;
  resize: none;
  box-sizing: border-box;
}
</style>
