<template>
  <div id="container" />
</template>
<script>
import G6 from "@antv/g6";
// const axios = require("axios");
export default {
  props: {
    links: {
      type: Object,
      default: () => {},
    },
  },
  data() {
    return {
      fisheye: null,
    //   colors: [
    //     "#618DFF",
    //     "#81a7dc",
    //     "#417BFF",
    //     "#B8CDFF",
    //     "#1185cf",
    //     "#4BBFE7",
    //     "#8FABF2",
    //     "#A4D7FC",
    //     "#4bb8df"
    //   ],
    colors: [
        '#B8CDFF',
        // '#FED6FF',
        '#8ec8f2',
        '#c0a4eb',
        '#a4a6eb',
        '#a4caeb',
        '#a4d9eb',
        '#8e9cee',
        "#B8CDFF",
        "#1185cf",
        "#4BBFE7",
        // "#8FABF2",
        // "#1185cf",
        "#4bb8df"
    ],
      graph: null,
    };
  },
  watch: {
    links() {
      this.$nextTick(() => {
        this.initMap();
      });
    },
  },
  mounted() {
    this.$nextTick(() => {
      const mapBox = document.getElementById("map");
      this.svgSize = {
        width: mapBox.offsetWidth,
        height: mapBox.offsetHeight,
      };
      //   //   setTimeout(this.initNodes, 10)
      //   this.initNodes();
      this.initMap();
    });
  },
  methods: {
    resetData() {
      if (this.graph) {
        this.graph.destroy();
      }
    //   if (this.fisheye) {
    //     this.fisheye.destroy();
    //   }
      this.fisheye = null;
      this.graph = null;
    },
    initMap() {
      this.resetData();
      this.fisheye = new G6.Fisheye({
        r: 180,
        showLabel: true,
        delegateStyle: {
          fill: "#0095ff",
          lineDash: [5, 5],
          stroke: "#666",
        },
      });
      const container = document.getElementById("container");
      const { width, height } = this.svgSize;
      this.graph = new G6.Graph({
        container: "container",
        width,
        height,
        plugins: [this.fisheye],
        modes: {
          default: ["zoom-canvas", "drag-canvas", "drag-node"],
        },

        layout: {
          type: "force",
          // nodeSize: (d) => {
          //     return d.size / 2 + 5;
          // },
          nodeStrength: -200,
          collideStrength: 0.8,
          alphaDecay: 0.05,
        },
      });
      this.getData();
      if (typeof window !== "undefined")
        window.onresize = () => {
          if (!this.graph || this.graph.get("destroyed")) return;
          if (!container || !container.scrollWidth || !container.scrollHeight)
            return;
          this.graph.changeSize(this.svgSize.width, this.svgSize.height);
        };
    },
    getData() {
      if (!this.links.nodes) {
          return
      }
      this.links.nodes.forEach((node) => {
        node.label = node.id;
        node.size = Math.random() * 30 + 10;
        node.style = {
          fill: this.colors[Math.floor(Math.random() * 9)],
          lineWidth: 0,
        };
      });

      this.graph.data(this.links);
      this.graph.render();
      this.graph.getNodes().forEach((node) => {
        node
          .getContainer()
          .getChildren()
          .forEach((shape) => {
            if (shape.get("type") === "text") shape.hide();
          });
      });

      //   axios.get(
      //     "https://gw.alipayobjects.com/os/bmw-prod/afe8b2a6-f691-4070-aa73-46fc07fd1171.json"
      //   )
      //     // .then((res) => res.json())
      //     .then((data) => {
      //         console.log('data', data.data)
      //       data.data.nodes.forEach((node) => {

      //         node.label = node.id;
      //         node.size = Math.random() * 30 + 10;
      //         node.style = {
      //           fill: this.colors[Math.floor(Math.random() * 9)],
      //           lineWidth: 0,
      //         };
      //       });

      //       this.graph.data(data.data);
      //       this.graph.render();
      //       this.graph.getNodes().forEach((node) => {
      //         node
      //           .getContainer()
      //           .getChildren()
      //           .forEach((shape) => {
      //             if (shape.get("type") === "text") shape.hide();
      //           });
      //       });
      //     });
    },
  },
};
</script>
<style lang="less" scoped>
</style>